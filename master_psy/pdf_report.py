"""Writes the texts of one pair of values as a PDF.

The form is the one `utils/import_qualtrics.py` reads back: the pair as title, then
for each hypothesis the lines `Hypothesis:`, `Vignette:` and `Question:`, each marker
on a line of its own. The writer used for the thesis was never committed (its folder
is ignored by Git); only this form is known of it, not its layout.
"""

import logging
import os
from typing import List, Tuple
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from domain.values import ValuePair

logger = logging.getLogger(__name__)

# Characters the PDF's standard font lacks although French texts use them.
_SPACES = str.maketrans({"\u202f": "\u00a0", "\u2009": "\u00a0", "\u2011": "-"})


def save_to_pdf(value_pair: ValuePair, results: List[dict], output_dir: str = "output") -> str:
    """Write the results of a pair and return the path of the PDF."""
    first, second = value_pair.value1.name, value_pair.value2.name
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, f"{first}_vs_{second}.pdf")

    styles = getSampleStyleSheet()
    body = styles["BodyText"]
    story = [Paragraph(_text(f"{first} vs {second}"), styles["Title"])]
    for entry in results:
        story.append(Paragraph(_text(f"Hypothesis: {entry['hypothesis']}"), styles["Heading2"]))
        story += [Paragraph("Vignette:", body), Paragraph(_text(entry["vignette"]), body)]
        for marker, question in _questions(entry):
            story += [Paragraph(_text(marker), body), Paragraph(_text(question), body)]
        story.append(Spacer(1, 12))
    SimpleDocTemplate(path, pagesize=A4, title=f"{first} vs {second}").build(story)
    return path


def _questions(entry: dict) -> List[Tuple[str, str]]:
    if "questions" in entry:
        return [(f"Question ({label}):", text) for label, text in entry["questions"].items()]
    return [("Question:", entry["question"])]


def _text(text: str) -> str:
    text = text.translate(_SPACES)
    unknown = sorted({c for c in text if not _printable(c)})
    if unknown:
        logger.warning(f"Characters the PDF font cannot show: {' '.join(unknown)}")
    return escape(text)


def _printable(char: str) -> bool:
    try:
        char.encode("cp1252")
    except UnicodeEncodeError:
        return False
    return True
