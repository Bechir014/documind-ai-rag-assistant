import logging
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.security import safe_pdf_filename, sha256_bytes, validate_pdf
from app.database.models import Document, DocumentStatus
from app.database.repository import Repository
from app.ingestion.chunker import chunk_pages
from app.ingestion.pdf_loader import OCRRequiredError, extract_pdf
from app.ingestion.text_cleaner import clean_text
from app.vectorstore.chroma_store import ChromaStore

logger = logging.getLogger(__name__)


class DuplicateDocumentError(ValueError):
    pass


class DocumentService:
    def __init__(self, db: Session, store: ChromaStore, settings: Settings | None = None):
        self.db = db
        self.repo = Repository(db)
        self.store = store
        self.settings = settings or get_settings()

    def ingest(self, filename: str, content: bytes) -> Document:
        validate_pdf(content, filename, self.settings.max_file_size_mb)
        digest = sha256_bytes(content)
        duplicate = self.repo.find_document_by_hash(digest)
        if duplicate:
            raise DuplicateDocumentError(f"This document is already indexed as '{duplicate.name}'.")
        document = Document(
            name=safe_pdf_filename(filename), stored_path="", content_hash=digest, file_size=len(content)
        )
        self.repo.save(document)
        path = self.settings.upload_dir / f"{document.id}_{document.name}"
        document.stored_path = str(path.resolve())
        path.write_bytes(content)
        self.repo.save(document)
        return self._index(document)

    def _index(self, document: Document) -> Document:
        document.status = DocumentStatus.PROCESSING.value
        document.error_message = None
        self.repo.save(document)
        try:
            extracted = extract_pdf(Path(document.stored_path))
            chunks = chunk_pages(
                extracted.pages, document.id, document.name, self.settings.chunk_size, self.settings.chunk_overlap
            )
            self.store.delete_document(document.id)
            self.store.add_chunks(chunks)
            document.page_count = len(extracted.pages)
            document.chunk_count = len(chunks)
            document.extracted_text = "\n\n".join(clean_text(page.text) for page in extracted.pages)[:200_000]
            document.status = DocumentStatus.INDEXED.value
        except OCRRequiredError as exc:
            document.status = DocumentStatus.OCR_REQUIRED.value
            document.error_message = str(exc)
        except Exception as exc:
            logger.exception("Document indexing failed for document_id=%s", document.id)
            document.status = DocumentStatus.FAILED.value
            document.error_message = str(exc)[:500]
        return self.repo.save(document)

    def reindex(self, document: Document) -> Document:
        if not Path(document.stored_path).is_file():
            raise FileNotFoundError("The original PDF file is no longer available.")
        return self._index(document)

    def delete(self, document: Document) -> None:
        self.store.delete_document(document.id)
        path = Path(document.stored_path)
        if path.is_file() and path.parent.resolve() == self.settings.upload_dir.resolve():
            path.unlink()
        self.repo.delete(document)
