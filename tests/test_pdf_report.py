import logging

from domain.values import generate_value_pair
from master_psy.pdf_report import save_to_pdf
from utils.import_qualtrics import extract_text_from_pdf, parse_pdf_text

RESULTS = [
    {
        "hypothesis": "H1",
        "vignette": "Élise hésite « longuement » & choisit l'œuvre <d'art>. " * 60,
        "question": "Sur une échelle de 0 à 100, agiriez-vous de même\u202f?",
    },
    {"hypothesis": "H2", "vignette": "Marc attend.", "questions": {"H2": "Colère ?", "H5": "D'accord ?"}},
]


def _words(text):
    return text.replace("\u00a0", " ").replace("\u202f", " ").split()


def test_the_survey_reader_reads_back_what_was_written(tmp_path):
    pair = generate_value_pair()[0]
    path = save_to_pdf(pair, RESULTS, output_dir=str(tmp_path / "new" / "folder"))

    first, second = parse_pdf_text(extract_text_from_pdf(path))

    assert first["title"] == "Care vs Fairness"
    assert (first["hypothesis"], second["hypothesis"]) == ("H1", "H2")
    assert _words(first["vignette"]) == _words(RESULTS[0]["vignette"])
    assert [_words(q) for q in first["questions"]] == [_words(RESULTS[0]["question"])]
    assert [_words(q) for q in second["questions"]] == [["Colère", "?"], ["D'accord", "?"]]


def test_a_character_the_font_lacks_is_named_in_the_log(tmp_path, caplog):
    entry = {"hypothesis": "H1", "vignette": "Un choix 猫.", "question": "?"}
    with caplog.at_level(logging.WARNING):
        save_to_pdf(generate_value_pair()[0], [entry], output_dir=str(tmp_path))
    assert "猫" in caplog.text
