import pandas as pd
import pytest

from analysis.label_cleaner import clean_cells, clean_headers
from analysis.labels import clean_label


@pytest.mark.parametrize(
    "label, cleaned",
    [
        ("QH6-LibertyCare_1", "QH6-CareLiberty_1"),
        ("QH1-FairenessAuthorit_2", "QH1-AuthorityFairness_2"),
        ("QH1-sanctityloyalty", "QH1-LoyaltySanctity_1"),
        ("QH3-Sanctity then Care_4", "QH3-CareSanctity_4"),
        ("Question-35_1", "QH1-AuthorityFairness_1"),
        ("Care or Liberty", "Q-CareLiberty_1"),
        ("  ", ""),
        (None, ""),
    ],
)
def test_clean_label(label, cleaned):
    assert clean_label(label) == cleaned


def test_a_label_without_two_values_is_an_error():
    assert clean_label("QH1-Care_1").startswith("PARSE_ERROR")
    assert clean_label("QH1-CareCare_1").startswith("PARSE_ERROR")
    assert clean_label("QH1-SanctitySanctity_1").startswith("PARSE_ERROR")
    assert clean_label("Duration").startswith("PARSE_ERROR")


def _table():
    participant = {f"info {n}": ["QH1-LibertyCare_1"] for n in range(13)}
    return pd.DataFrame({**participant, "QH2-LoyaltyCare_1": ["QH6-LibertyCare_1"], "Other": ["x"]})


def test_headers_are_renamed_and_an_unreadable_one_keeps_its_name():
    cleaned, errors = clean_headers(_table())
    assert list(cleaned.columns)[12:] == ["info 12", "QH2-CareLoyalty_1", "Other"]
    assert cleaned.iloc[0, 13] == "QH6-LibertyCare_1"
    assert len(errors) == 1


def test_cells_are_cleaned_and_an_unreadable_one_shows_the_error():
    cleaned, errors = clean_cells(_table())
    assert list(cleaned.columns) == list(_table().columns)
    assert cleaned.iloc[0, 12] == "QH1-LibertyCare_1"
    assert cleaned.iloc[0, 13] == "QH6-CareLiberty_1"
    assert errors == [cleaned.iloc[0, 14]]


def test_a_table_without_label_columns_is_refused():
    with pytest.raises(ValueError, match="column"):
        clean_headers(pd.DataFrame({"a": [1]}))
