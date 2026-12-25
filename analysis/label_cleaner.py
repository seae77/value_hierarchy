"""Clean the question labels of a survey workbook.

    python -m analysis.label_cleaner INPUT.xlsx OUTPUT.xlsx [--cells] [--sheet Sheet0]

By default the column headers are renamed; a header that cannot be read keeps its
name. With --cells the labels are the cells of those columns; a cell that cannot be
read shows PARSE_ERROR and the reason.
"""

import argparse
from typing import List, Tuple

import pandas as pd

from analysis.labels import PARSE_ERROR, clean_label

# The survey export starts with thirteen columns about the participant and the session
FIRST_LABEL_COLUMN = 14


def clean_headers(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """Return the table with cleaned column names, and the errors."""
    cleaned = {column: clean_label(column) for column in _label_columns(df)}
    errors = [text for text in cleaned.values() if text.startswith(PARSE_ERROR)]
    renames = {old: new for old, new in cleaned.items() if not new.startswith(PARSE_ERROR)}
    return df.rename(columns=renames), errors


def clean_cells(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """Return the table with the cells of the label columns cleaned, and the errors."""
    result = df.copy()
    errors: List[str] = []
    for column in _label_columns(df):
        result[column] = df[column].astype(str).apply(clean_label)
        errors += [text for text in result[column] if text.startswith(PARSE_ERROR)]
    return result, errors


def _label_columns(df: pd.DataFrame) -> list:
    columns = list(df.columns)[FIRST_LABEL_COLUMN - 1 :]
    if not columns:
        raise ValueError(
            f"No column from number {FIRST_LABEL_COLUMN} onwards; the table has {len(df.columns)}."
        )
    return columns


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean the question labels of a survey workbook.")
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--sheet", default="Sheet0")
    parser.add_argument("--cells", action="store_true", help="clean the cells, not the headers")
    args = parser.parse_args()

    table = pd.read_excel(args.input, sheet_name=args.sheet)
    cleaned, errors = (clean_cells if args.cells else clean_headers)(table)
    cleaned.to_excel(args.output, sheet_name="Cleaned Data", index=False)
    for error in errors:
        print(error)
    print(f"{args.output}: {len(errors)} labels could not be read")


if __name__ == "__main__":
    main()
