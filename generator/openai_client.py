import logging

from openai import OpenAI

from generator.settings import SETTINGS, Call

ROLE = (
    "Vous êtes ChatGPT. Vous allez produire exactement le texte {text} tel qu'il vous a été demandé, "
    "en restant neutre et factuel."
)


class ModelCallError(RuntimeError):
    """The model gave no text: the call failed or its answer was empty."""


class OpenAIClient:
    """The four calls of the project: scenario, vignette, review and question.

    Each call has its model, temperature and length in `generation.json`. A call
    that fails, or is answered without a text, raises ModelCallError.
    """

    def __init__(self, api_key: str) -> None:
        self.client = OpenAI(api_key=api_key)
        self.logger = logging.getLogger(self.__class__.__name__)

    def generate_scenario(self, prompt: str) -> str:
        """Generate a single scenario text from a user-provided prompt."""
        return self._generate(SETTINGS.scenario, ROLE.format(text="du scénario"), prompt)

    def generate_vignette(self, prompt: str) -> str:
        """Generate the final combined vignette text from a user-provided prompt."""
        return self._generate(SETTINGS.vignette, ROLE.format(text="de la vignette"), prompt)

    def generate_question(self, prompt: str) -> str:
        """Generate the final question text from a user-provided question prompt."""
        return self._generate(SETTINGS.question, ROLE.format(text="de la question"), prompt)

    def review(self, system_prompt: str, user_prompt: str) -> str:
        """Return the vignette as checked, and reworded where needed, by the reviewer's prompts."""
        return self._generate(SETTINGS.review, system_prompt, user_prompt)

    def _generate(self, call: Call, system_prompt: str, user_prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=call.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=call.temperature,
                max_tokens=call.max_tokens,
            )
            content = (response.choices[0].message.content or "").strip()
        except Exception as e:
            raise ModelCallError(f"{call.model}: {type(e).__name__}: {e}") from e
        if not content:
            raise ModelCallError(f"{call.model}: empty answer")
        self.logger.debug(f"Generated content:\n{content}")
        return content
