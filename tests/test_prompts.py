import json

import pytest

from domain.hypothesis_types import HypothesisType
from domain.values import Value, ValuePair, generate_value_pair, load_values
from generator import vignette_generator
from generator.settings import GENERATION_FILE, Words, load_settings
from generator.vignette_generator import (
    combine_scenarios_prompt,
    generate_single_scenario_prompt,
)


def sample_pair():
    v1 = Value(name="Care", definition="defA", descriptive_keywords=["a"], example_phrases=["p"])
    v2 = Value(name="Fairness", definition="defB", descriptive_keywords=["b"], example_phrases=["p"])
    return ValuePair(v1, v2)


def test_single_scenario_prompt_contains_definition_and_keywords():
    v = Value(name="Care", definition="defA", descriptive_keywords=["a", "b"], example_phrases=["p"])
    prompt = generate_single_scenario_prompt(v)
    assert "EXACTEMENT 60 mots" in prompt or "EXACTEMENT 60" in prompt
    assert "defA" in prompt
    assert "a" in prompt and "b" in prompt


def test_combine_scenarios_varies_by_hypothesis():
    A, B = "Scenario A text", "Scenario B text"
    pair = sample_pair()
    p1 = combine_scenarios_prompt(A, B, HypothesisType.H1, pair)
    p2 = combine_scenarios_prompt(A, B, HypothesisType.H2, pair)
    assert p1 != p2
    assert "EXACTEMENT 110 mots" in p1 or "EXACTEMENT 110" in p1



def test_the_lengths_in_the_prompts_come_from_the_settings(monkeypatch):
    words = Words(scenario=61, vignette=111, story=121, question=21, normative_sentence=11)
    monkeypatch.setattr(vignette_generator, "WORDS", words)
    pair = sample_pair()

    assert "EXACTEMENT 61 mots" in generate_single_scenario_prompt(pair.value1)
    for hypothesis, length in [("H1", 111), ("H2", 111), ("H3", 111), ("H4", 121), ("H5", 121), ("H6", 121)]:
        prompt = combine_scenarios_prompt("A", "B", HypothesisType(hypothesis), pair)
        assert f"{length} mots" in prompt
        assert "max 21 mots" in getattr(
            vignette_generator, f"generate_question_prompt_{hypothesis.lower()}"
        )("V", pair)
    assert "max 11 mots" in vignette_generator.generate_question_prompt_h5("V", pair)


def test_a_missing_or_unknown_setting_is_refused(tmp_path):
    data = json.loads(GENERATION_FILE.read_text(encoding="utf-8"))
    path = tmp_path / "generation.json"
    for change in ({"words": {"scenario": 60}}, {"words": {**data["words"], "title": 3}}):
        path.write_text(json.dumps({**data, **change}), encoding="utf-8")
        with pytest.raises(TypeError):
            load_settings(path)


def test_the_catalogue_gives_the_fifteen_pairs_of_the_study():
    pairs = [(p.value1.name, p.value2.name) for p in generate_value_pair()]
    assert len(set(pairs)) == 15
    assert pairs[0] == ("Care", "Fairness")


def test_a_repeated_value_name_is_refused(tmp_path):
    entry = {"name": "Care", "definition": "d", "descriptive_keywords": [], "example_phrases": []}
    path = tmp_path / "values.json"
    path.write_text(json.dumps([entry, entry]), encoding="utf-8")
    with pytest.raises(ValueError, match="unique"):
        load_values(path)
