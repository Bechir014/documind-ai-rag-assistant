from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.database.models import Base
from app.services.document_service import DocumentService
from app.vectorstore.chroma_store import ChromaStore
from tests.conftest import FakeEmbedder


def test_ingest_and_delete_real_pdf(tmp_path: Path, sample_pdf_bytes: bytes):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine, expire_on_commit=False)()
    settings = Settings(data_dir=tmp_path, database_url=f"sqlite:///{tmp_path / 'test.db'}")
    settings.ensure_directories()
    store = ChromaStore(FakeEmbedder(), str(tmp_path / "vectors"))
    service = DocumentService(db, store, settings)
    document = service.ingest("annual report.pdf", sample_pdf_bytes)
    assert document.status == "indexed"
    assert document.page_count == 1
    assert document.chunk_count >= 1
    assert store.search("revenue", 3, document.id)
    stored_path = Path(document.stored_path)
    service.delete(document)
    assert not stored_path.exists()
    assert store.search("revenue", 3, document.id) == []
