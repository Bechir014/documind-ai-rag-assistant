from app.ingestion.chunker import TextChunk
from app.vectorstore.chroma_store import ChromaStore
from tests.conftest import FakeEmbedder


def test_semantic_search_filter_and_deletion(tmp_path):
    store = ChromaStore(FakeEmbedder(), str(tmp_path / "chroma"))
    chunks = [
        TextChunk("d1", "finance.pdf", 1, "d1:p1:c0", "Revenue and profit increased."),
        TextChunk("d2", "security.pdf", 3, "d2:p3:c0", "Customer security is the principal risk."),
    ]
    store.add_chunks(chunks)
    result = store.search("What is the security risk?", 2, "d2")
    assert result[0].metadata["document_id"] == "d2"
    assert result[0].metadata["page_number"] == 3
    store.delete_document("d2")
    assert store.search("security risk", 2, "d2") == []
