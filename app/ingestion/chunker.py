from dataclasses import dataclass

from app.ingestion.pdf_loader import PDFPage
from app.ingestion.text_cleaner import clean_text


@dataclass(frozen=True)
class TextChunk:
    document_id: str
    document_name: str
    page_number: int
    chunk_id: str
    chunk_text: str

    def metadata(self) -> dict[str, str | int]:
        return {
            "document_id": self.document_id,
            "document_name": self.document_name,
            "page_number": self.page_number,
            "chunk_id": self.chunk_id,
        }


def chunk_pages(
    pages: list[PDFPage], document_id: str, document_name: str, chunk_size: int, overlap: int
) -> list[TextChunk]:
    if overlap >= chunk_size:
        raise ValueError("Chunk overlap must be smaller than chunk size.")
    chunks: list[TextChunk] = []
    for page in pages:
        text = clean_text(page.text)
        start = 0
        page_index = 0
        while start < len(text):
            hard_end = min(start + chunk_size, len(text))
            end = hard_end
            if hard_end < len(text):
                boundary = max(text.rfind("\n", start, hard_end), text.rfind(". ", start, hard_end))
                if boundary > start + chunk_size // 2:
                    end = boundary + 1
            content = text[start:end].strip()
            if content:
                chunk_id = f"{document_id}:p{page.page_number}:c{page_index}"
                chunks.append(TextChunk(document_id, document_name, page.page_number, chunk_id, content))
                page_index += 1
            if end >= len(text):
                break
            start = max(start + 1, end - overlap)
    return chunks
