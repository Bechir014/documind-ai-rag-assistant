from pathlib import Path

import pytest

from app.ingestion.pdf_loader import OCRRequiredError, extract_pdf


def test_extract_pdf_preserves_page_numbers(tmp_path: Path, sample_pdf_bytes: bytes):
    path = tmp_path / "report.pdf"
    path.write_bytes(sample_pdf_bytes)
    result = extract_pdf(path)
    assert result.pages[0].page_number == 1
    assert "42 million euros" in result.pages[0].text


def test_scanned_or_empty_pdf_requests_ocr(tmp_path: Path):
    import fitz
    doc = fitz.open()
    doc.new_page()
    path = tmp_path / "scan.pdf"
    doc.save(path)
    doc.close()
    with pytest.raises(OCRRequiredError, match="OCR"):
        extract_pdf(path)
