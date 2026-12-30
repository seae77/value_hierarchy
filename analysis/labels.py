"""The rule that brings a question label of the survey into one form.

`QH6-LibertyCare_1` becomes `QH6-CareLiberty_1`: known typing errors corrected, the
two values in alphabetical order, a missing number read as 1.
"""

import re
from typing import List, Optional, Tuple

import pandas as pd

from domain.values import values

CORE_VALUES = sorted(value.name for value in values)

# Typing errors and abbreviations found in the export
CORRECTIONS = {
    "Faireness": "Fairness",
    "Sanctit": "Sanctity",
    "Authorit": "Authority",
    "Sanvtity": "Sanctity",
}

# Labels without the names of their values; the pair is known from their place in the survey
OUTLIER_CORRECTIONS = {
    "Question-35_1": "QH1-FairnessAuthority_1",
    "QH6_1": "QH6-AuthoritySanctity_1",
}

PARSE_ERROR = "PARSE_ERROR"


def clean_label(label) -> str:
    """Return the label in its one form, "" for an empty cell, or a text starting with PARSE_ERROR."""
    if pd.isna(label):
        return ""
    original = str(label).strip()
    if not original:
        return ""

    parts = OUTLIER_CORRECTIONS.get(original, original).split("-")
    if len(parts) != 2:
        named = _values_named_in(original)
        if len(named) < 2:
            return f"{PARSE_ERROR}: No hyphen in '{original}'"
        return _label("Q", named[0], named[1], "1")

    prefix, rest = parts
    pair_text, *numbers = rest.split("_")
    pair = _pair(pair_text)
    if pair is None:
        return f"{PARSE_ERROR}: Could not identify values in '{original}'"
    return _label(prefix, *pair, numbers[0] if numbers else "1")


def _label(prefix: str, first: str, second: str, number: str) -> str:
    first, second = sorted([first, second])
    return f"{prefix}-{first}{second}_{number}"


def _pair(text: str) -> Optional[Tuple[str, str]]:
    """The two values written one after the other, or else the first two named anywhere in the text."""
    for wrong, right in CORRECTIONS.items():
        # (?!y): "Sanctit" is also the start of the right "Sanctity"
        text = re.sub(re.escape(wrong) + "(?!y)", right, text)
    by_lower = {value.lower(): value for value in CORE_VALUES}
    lowered = text.lower()
    for first in CORE_VALUES:
        if lowered.startswith(first.lower()):
            second = by_lower.get(lowered[len(first):])
            if second and second != first:
                return first, second
    named = _values_named_in(text)
    return (named[0], named[1]) if len(named) >= 2 else None


def _values_named_in(text: str) -> List[str]:
    return [value for value in CORE_VALUES if value.lower() in text.lower()]
