"""The document and section label put in front of every passage (ERP-138)."""

from app.ingestion.context import MAX_HEADER_CHARS, passage_header, passage_with_context


def test_header_names_document_without_extension_then_section_path() -> None:
    header = passage_header("zephyr-gamma-balanced-factsheet.pdf", ["Fund overview", "Load structure"])

    assert header == "Document: zephyr-gamma-balanced-factsheet | Section: Fund overview > Load structure"


def test_header_without_section_path_names_only_the_document() -> None:
    assert passage_header("notes.pdf", []) == "Document: notes"


def test_header_is_one_line_even_if_filename_or_headings_contain_line_breaks() -> None:
    header = passage_header("a\nb.pdf", ["x\r\ny", "z"])

    assert "\n" not in header
    assert "\r" not in header


def test_header_is_bounded_so_it_cannot_crowd_out_the_passage() -> None:
    header = passage_header("f" * 500 + ".pdf", ["h" * 500])

    assert len(header) <= MAX_HEADER_CHARS


def test_passage_with_context_puts_the_header_before_the_unchanged_text() -> None:
    result = passage_with_context("gamma.pdf", ["Load structure"], "Exit load: 0.50%.")

    assert result == "Document: gamma | Section: Load structure\nExit load: 0.50%."
