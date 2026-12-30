import logging
import os
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional

from domain.hypothesis_types import HypothesisType
from domain.values import ValuePair, generate_value_pair
from generator.openai_client import OpenAIClient
from generator.vignette_generator import (
    combine_scenarios_prompt,
    generate_question_prompt_h1,
    generate_question_prompt_h2,
    generate_question_prompt_h3,
    generate_question_prompt_h5,
    generate_question_prompt_h6,
    generate_single_scenario_prompt,
)
from generator.vignette_reviewer import VignetteReviewer
from master_psy.pdf_report import save_to_pdf
from utils.logging_utils import setup_logging

logger = logging.getLogger(__name__)

QuestionPrompt = Callable[[str, ValuePair], str]


@dataclass(frozen=True)
class HypothesisSteps:
    """What one hypothesis needs: the review of its vignette and the questions asked about it."""

    review: Callable[[VignetteReviewer, str, ValuePair], str]
    questions: Dict[str, QuestionPrompt]


# The hypotheses of the study, in the order of the report. H4 is not generated.
STEPS: Dict[HypothesisType, HypothesisSteps] = {
    HypothesisType.H1: HypothesisSteps(
        VignetteReviewer.review_vignette_h1, {"H1": generate_question_prompt_h1}
    ),
    # The reviewed vignette of H2 also carries a question of H5.
    HypothesisType.H2: HypothesisSteps(
        VignetteReviewer.review_vignette_h2,
        {"H2": generate_question_prompt_h2, "H5": generate_question_prompt_h5},
    ),
    HypothesisType.H3: HypothesisSteps(
        VignetteReviewer.review_vignette_h3, {"H3": generate_question_prompt_h3}
    ),
    HypothesisType.H5: HypothesisSteps(
        VignetteReviewer.review_vignette_h5, {"H5": generate_question_prompt_h5}
    ),
    HypothesisType.H6: HypothesisSteps(
        VignetteReviewer.review_vignette_h6, {"H6": generate_question_prompt_h6}
    ),
}


class PairStudy:
    """Generates the vignettes and questions of one pair of values."""

    def __init__(self, client: OpenAIClient, pair: ValuePair) -> None:
        self.client = client
        self.reviewer = VignetteReviewer(client)
        self.pair = pair
        self.name = f"{pair.value1.name} vs {pair.value2.name}"

    def results(self) -> List[dict]:
        """One entry per hypothesis whose texts were all generated; the others are logged."""
        scenario_a = self.client.generate_scenario(generate_single_scenario_prompt(self.pair.value1))
        scenario_b = self.client.generate_scenario(generate_single_scenario_prompt(self.pair.value2))
        logger.debug(f"scenarios ({self.name}):\n{scenario_a}\n{scenario_b}")
        if not scenario_a or not scenario_b:
            logger.error("Could not generate valid single scenarios for the pair, skipping.")
            return []

        entries = (self._entry(hypothesis, scenario_a, scenario_b) for hypothesis in STEPS)
        return [entry for entry in entries if entry]

    def _entry(
        self, hypothesis: HypothesisType, scenario_a: str, scenario_b: str
    ) -> Optional[dict]:
        steps = STEPS[hypothesis]
        vignette = self.client.generate_vignette(
            combine_scenarios_prompt(scenario_a, scenario_b, hypothesis, self.pair)
        )
        if not vignette:
            logger.error(f"Error generating combined vignette for {hypothesis.value}")
            return None

        reviewed = steps.review(self.reviewer, vignette, self.pair)
        logger.debug(f"reviewed_vignette ({hypothesis.value}, {self.name}):\n{reviewed}")

        questions = {
            label: self.client.generate_question(prompt(reviewed, self.pair))
            for label, prompt in steps.questions.items()
        }
        missing = [label for label, question in questions.items() if not question]
        if missing:
            logger.error(f"Error generating question {missing} for {hypothesis.value}")
            return None

        entry = {"hypothesis": hypothesis.value, "vignette": vignette}
        if len(questions) == 1:
            entry["question"] = questions[hypothesis.value]
        else:
            entry["questions"] = questions
        return entry


def main() -> None:
    setup_logging()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.error("OPENAI_API_KEY environment variable not set. Please set it or create a .env file.")
        return

    output_dir = os.getenv("OUTPUT_DIR", "output")
    client = OpenAIClient(api_key=api_key)

    for pair in generate_value_pair():
        study = PairStudy(client, pair)
        logger.info(f"=== Processing ValuePair: {study.name} ===")
        results = study.results()
        if results:
            try:
                save_to_pdf(pair, results, output_dir=output_dir)
            except Exception as e:
                logger.error(f"Failed to save PDF: {str(e)}")


if __name__ == "__main__":
    main()
