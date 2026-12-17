from dataclasses import dataclass
from pathlib import Path

import fitz


class PDFExtractionError(Exception):
    pass


class OCRRequiredError(PDFExtractionError):
    pass


@dataclass(frozen=True)
class PDFPage:
    page_number: int
    text: str


@dataclass(frozen=True)
class ExtractedPDF:
    pages: list[PDFPage]

    @property
    def text(self) -> str:
        return "\n\n".join(page.text for page in self.pages if page.text)


def extract_pdf(path: Path) -> ExtractedPDF:
    try:
        with fitz.open(path) as document:
            pages = [PDFPage(index + 1, page.get_text("text")) for index, page in enumerate(document)]
    except (fitz.FileDataError, RuntimeError) as exc:
        raise PDFExtractionError("The PDF is corrupted, encrypted, or unreadable.") from exc
    if not pages:
        raise PDFExtractionError("The PDF contains no pages.")
    meaningful = sum(len(page.text.strip()) for page in pages)
    if meaningful < max(20, len(pages) * 5):
        raise OCRRequiredError("No usable text was found. This appears to be a scanned PDF; OCR is required.")
    return ExtractedPDF(pages)
