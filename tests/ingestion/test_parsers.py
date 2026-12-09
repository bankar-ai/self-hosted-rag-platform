# tests/ingestion/test_parsers.py
from app.ingestion.config import IngestionSettings
from app.ingestion.parsers import needs_fallback, parse_pdf, restore_missing_lines


def _settings():
    return IngestionSettings(chunk_size=1500, chunk_overlap=200, ocr_text_threshold=20)


# --- needs_fallback: pure unit tests, no real parsing ---


def test_needs_fallback_true_for_low_text_page():
    fast_pages = [{"text": " ", "tables": [], "metadata": {"page_number": 1}}]
    assert needs_fallback(fast_pages, ocr_text_threshold=20) is True


def test_needs_fallback_true_when_table_detected():
    # Real pymupdf4llm (layout-analysis mode, the installed default) represents
    # detected regions as "page_boxes" entries with a "class" field, e.g. one
    # with class "table" for a detected table region.
    fast_pages = [
        {
            "text": "plenty of readable text here to pass the threshold check",
            "page_boxes": [{"index": 0, "class": "table", "bbox": (0, 0, 1, 1), "pos": (0, 10)}],
            "metadata": {"page_number": 1},
        }
    ]
    assert needs_fallback(fast_pages, ocr_text_threshold=20) is True


def test_needs_fallback_false_for_normal_text_page():
    fast_pages = [
        {
            "text": "plenty of readable text here to pass the threshold check",
            "page_boxes": [{"index": 0, "class": "section-header", "bbox": (0, 0, 1, 1), "pos": (0, 10)}],
            "metadata": {"page_number": 1},
        }
    ]
    assert needs_fallback(fast_pages, ocr_text_threshold=20) is False


# --- parse_pdf: real parsing against generated fixture PDFs ---


def test_parse_pdf_uses_fast_path_for_simple_text(simple_text_pdf):
    pages, parser_used, confidence = parse_pdf(simple_text_pdf, _settings())
    assert parser_used == "fast"
    assert confidence == "high"
    assert len(pages) == 1
    assert "introduction" in pages[0]["text"].lower()
    assert pages[0]["page_number"] == 1


def test_parse_pdf_falls_back_to_quality_for_table(table_pdf, monkeypatch):
    monkeypatch.setattr(
        "app.ingestion.parsers.call_docling_service",
        lambda pdf_path, settings: ([{"text": "R0C0 R0C1 R1C0 R1C1", "page_number": 1}], "good"),
    )
    pages, parser_used, confidence = parse_pdf(table_pdf, _settings())
    assert parser_used == "quality"
    assert confidence == "good"
    assert len(pages) >= 1


def test_parse_pdf_falls_back_to_quality_for_scanned_page(scanned_pdf, monkeypatch):
    monkeypatch.setattr(
        "app.ingestion.parsers.call_docling_service",
        lambda pdf_path, settings: ([{"text": "scanned content", "page_number": 1}], "poor"),
    )
    pages, parser_used, confidence = parse_pdf(scanned_pdf, _settings())
    assert parser_used == "quality"
    assert confidence == "poor"


# --- ERP-139: text the quality parser drops from figures is restored from the PDF text layer ---


def test_restore_missing_lines_appends_only_lines_the_quality_text_lacks():
    quality = [{"text": "# Gamma Fund\n\nExit load: 1%\n\n<!-- image -->", "page_number": 1}]
    native = {1: ["Gamma Fund", "Exit load: 1%", "Risk level: Moderately High"]}
    restored = restore_missing_lines(quality, native)
    assert "Risk level: Moderately High" in restored[0]["text"]
    assert restored[0]["text"].count("Exit load: 1%") == 1
    assert restored[0]["text"].count("Gamma Fund") == 1


def test_restore_missing_lines_ignores_case_markdown_and_spacing_differences():
    quality = [{"text": "| **Min SIP** | Rs  1,000 |", "page_number": 2}]
    native = {2: ["Min SIP", "Rs 1,000"]}
    assert restore_missing_lines(quality, native) == quality


def test_restore_missing_lines_leaves_pages_without_native_text_unchanged():
    quality = [{"text": "scanned page text", "page_number": 3}]
    assert restore_missing_lines(quality, {}) == quality


def test_parse_pdf_restores_text_dropped_by_the_quality_parser(simple_text_pdf, monkeypatch):
    monkeypatch.setattr("app.ingestion.parsers.needs_fallback", lambda *_: True)
    monkeypatch.setattr(
        "app.ingestion.parsers.parse_quality",
        lambda *_: ([{"text": "<!-- image -->", "page_number": 1}], "good"),
    )
    pages, parser_used, confidence = parse_pdf(simple_text_pdf, _settings())
    assert parser_used == "quality"
    assert confidence == "good"
    assert "introduction" in pages[0]["text"].lower()


def test_restore_missing_lines_skips_running_headers_and_footers():
    quality = [{"text": "body one", "page_number": 1}, {"text": "body two", "page_number": 2}]
    native = {
        1: ["Sample footer. Not a real fund.", "Page 1", "Risk level: High"],
        2: ["Sample footer. Not a real fund.", "Page 2"],
    }
    restored = restore_missing_lines(quality, native)
    assert restored[0]["text"].endswith("Risk level: High")
    assert "footer" not in restored[0]["text"] and "Page" not in restored[0]["text"]
    assert restored[1] == quality[1]
