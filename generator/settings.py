"""How the texts are generated: the model of each call and the length asked for.

`generation.json` is the only place for these values; the prompts, the client and
the reviewer read them from here.
"""

import json
from dataclasses import dataclass
from pathlib import Path

GENERATION_FILE = Path(__file__).with_name("generation.json")


@dataclass(frozen=True)
class Call:
    model: str
    temperature: float
    max_tokens: int


@dataclass(frozen=True)
class Words:
    """Lengths written into the prompts: exact for scenario and vignette, a maximum for the rest."""

    scenario: int
    vignette: int
    story: int
    question: int
    normative_sentence: int


@dataclass(frozen=True)
class GenerationSettings:
    scenario: Call
    vignette: Call
    review: Call
    question: Call
    words: Words


def load_settings(path: Path = GENERATION_FILE) -> GenerationSettings:
    """Read the settings; a missing or unknown name is refused (TypeError)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    calls = {name: Call(**call) for name, call in data["calls"].items()}
    return GenerationSettings(**calls, words=Words(**data["words"]))


SETTINGS = load_settings()
