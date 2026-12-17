from app.ingestion.chunker import chunk_pages
from app.ingestion.pdf_loader import PDFPage
from app.ingestion.text_cleaner import clean_text


def test_clean_text_repairs_hyphenation_and_spacing():
    assert clean_text("enter-\nprise   data") == "enterprise data"


def test_chunks_preserve_required_metadata():
    chunks = chunk_pages([PDFPage(7, "Revenue grew. " * 50)], "doc-1", "annual.pdf", 200, 30)
    assert len(chunks) > 1
    assert chunks[0].metadata() == {"document_id": "doc-1", "document_name": "annual.pdf",
                                     "page_number": 7, "chunk_id": "doc-1:p7:c0"}
    assert chunks[0].chunk_text
