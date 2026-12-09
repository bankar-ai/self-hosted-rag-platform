import pytest

from app.ingestion.filenames import safe_filename


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("report.pdf", "report.pdf"),
        ("Q3 factsheet (final).pdf", "Q3 factsheet (final).pdf"),
        ("रिपोर्ट.pdf", "रिपोर्ट.pdf"),
        ("../../x.pdf", "x.pdf"),
        ("/etc/x.pdf", "x.pdf"),
        (r"..\..\x.pdf", "x.pdf"),
        (r"C:\temp\x.pdf", "x.pdf"),
        ("bad\x00na\nme.pdf", "badname.pdf"),
        ("..", "upload.pdf"),
        (".", "upload.pdf"),
        ("   ", "upload.pdf"),
        ("folder/", "upload.pdf"),
    ],
)
def test_safe_filename(raw, expected):
    assert safe_filename(raw) == expected


def test_long_name_is_cut_to_200_characters_and_stays_a_pdf():
    result = safe_filename("a" * 400 + ".PDF")

    assert len(result) == 200
    assert result.endswith(".PDF")


def test_long_name_without_pdf_extension_is_cut_to_200_characters():
    assert safe_filename("a" * 400) == "a" * 200
