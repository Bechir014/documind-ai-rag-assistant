import pytest

from app.core.security import safe_pdf_filename, validate_pdf


def test_filename_cannot_traverse_directories():
    assert safe_pdf_filename("../../evil report.pdf") == "evil_report.pdf"


def test_pdf_magic_bytes_are_required():
    with pytest.raises(ValueError, match="valid PDF"):
        validate_pdf(b"not really a pdf", "fake.pdf", 25)
