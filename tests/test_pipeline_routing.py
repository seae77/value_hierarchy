import pytest

from domain.values import Value, ValuePair
from generator.openai_client import ModelCallError
from master_psy import pipeline as pl


class DummyOpenAIClient:
    """Answers with the kind of call; the call with a prompt containing `fail_on` fails."""

    def __init__(self, fail_on=None):
        self.fail_on = fail_on

    def _answer(self, kind, prompt):
        if self.fail_on and self.fail_on in prompt:
            raise ModelCallError("no answer")
        return kind

    def generate_scenario(self, prompt):
        return self._answer("SCENARIO", prompt)

    def generate_vignette(self, prompt):
        return self._answer("VIGNETTE", prompt)

    def review(self, system_prompt, user_prompt):
        return self._answer("REVIEWED", system_prompt)

    def generate_question(self, prompt):
        assert "REVIEWED" in prompt
        return self._answer("QUESTION", prompt)


@pytest.fixture
def dummy_pair():
    v1 = Value(name="A", definition="defA", descriptive_keywords=["ka"], example_phrases=["pa"])
    v2 = Value(name="B", definition="defB", descriptive_keywords=["kb"], example_phrases=["pb"])
    return ValuePair(v1, v2)


@pytest.fixture
def run(monkeypatch, tmp_path, dummy_pair):
    """Runs the pipeline on one pair and returns what it hands to the PDF writer."""

    def _run(client):
        saved = []
        monkeypatch.setattr(pl, "generate_value_pair", lambda: [dummy_pair])
        monkeypatch.setattr(pl, "OpenAIClient", lambda api_key: client)
        monkeypatch.setattr(
            pl, "save_to_pdf", lambda pair, results, output_dir: saved.append((pair, results, output_dir))
        )
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        monkeypatch.setenv("LOG_FILE", str(tmp_path / "run.log"))
        pl.main()
        return saved

    return _run


def test_pipeline_routing_handles_hypotheses(run, dummy_pair):
    [(pair, results, _)] = run(DummyOpenAIClient())

    assert pair is dummy_pair
    # H4 is not generated; H2 carries two questions
    assert [r["hypothesis"] for r in results] == ["H1", "H2", "H3", "H5", "H6"]
    assert results[1]["questions"] == {"H2": "QUESTION", "H5": "QUESTION"}
    assert all(r["question"] == "QUESTION" for r in results if r["hypothesis"] != "H2")
    assert {r["vignette"] for r in results} == {"VIGNETTE"}


def test_a_failed_question_leaves_out_its_hypothesis_only(run):
    # Only the question of H6 speaks of the observer's emotion being justified
    [(_, results, _)] = run(DummyOpenAIClient(fail_on="est justifiée"))
    assert [r["hypothesis"] for r in results] == ["H1", "H2", "H3", "H5"]


def test_a_failed_question_of_two_leaves_out_the_hypothesis(run):
    # The normative sentence belongs to H5, asked for H2's vignette and for its own
    [(_, results, _)] = run(DummyOpenAIClient(fail_on="phrase normative très courte"))
    assert [r["hypothesis"] for r in results] == ["H1", "H3", "H6"]


def test_a_failed_review_leaves_out_its_hypothesis_only(run):
    [(_, results, _)] = run(DummyOpenAIClient(fail_on="l'Hypothèse 6 (H6)"))
    assert [r["hypothesis"] for r in results] == ["H1", "H2", "H3", "H5"]


def test_no_scenario_writes_nothing(run):
    assert run(DummyOpenAIClient(fail_on="court scénario factuel")) == []


def test_pdf_output_dir_defaults(run, monkeypatch):
    monkeypatch.delenv("OUTPUT_DIR", raising=False)
    [(_, _, output_dir)] = run(DummyOpenAIClient())
    assert output_dir == "output"
