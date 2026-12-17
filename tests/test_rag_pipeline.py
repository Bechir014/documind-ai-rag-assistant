from types import SimpleNamespace

from app.rag.pipeline import RAGPipeline
from app.vectorstore.chroma_store import SearchResult


class FakeStore:
    def __init__(self, results): self.results = results
    def search(self, query, top_k, document_id=None): return self.results
    def representative_chunks(self, top_k, document_id=None): return self.results
    def page_chunks(self, page_number, document_id=None): return self.results


class FakeGenerator:
    def generate(self, messages, source_texts): return "Revenue was 42 million euros [S1]."


def settings(threshold=0.25):
    return SimpleNamespace(top_k=5, relevance_threshold=threshold)


def test_pipeline_returns_traceable_citation():
    result = SearchResult("Revenue was 42 million euros.",
                          {"document_id": "d1", "document_name": "annual.pdf", "page_number": 12,
                           "chunk_id": "d1:p12:c0"}, 0.92)
    answer = RAGPipeline(FakeStore([result]), FakeGenerator(), settings()).ask("What was revenue?")
    assert answer.grounded is True
    assert answer.citations[0].page_number == 12
    assert answer.citations[0].document_name == "annual.pdf"


def test_pipeline_refuses_unsupported_question():
    weak = SearchResult("Unrelated", {"document_id": "d1", "document_name": "x.pdf", "page_number": 1,
                                      "chunk_id": "d1:p1:c0"}, 0.1)
    answer = RAGPipeline(FakeStore([weak]), FakeGenerator(), settings(0.5)).ask("Who won the match?")
    assert answer.grounded is False
    assert "could not find" in answer.answer
    assert answer.citations == []


def test_summary_uses_representative_chunks_without_similarity_threshold():
    weak = SearchResult("MLflow manages the machine-learning lifecycle.",
                        {"document_id": "d1", "document_name": "mlflow.pdf", "page_number": 1,
                         "chunk_id": "d1:p1:c0"}, 0.0)
    answer = RAGPipeline(FakeStore([weak]), FakeGenerator(), settings(0.5)).ask("Summarize this PDF")
    assert answer.grounded is True
    assert answer.citations[0].document_name == "mlflow.pdf"


def test_page_reference_bypasses_semantic_threshold():
    page = SearchResult("Page six defines MLflow as a lifecycle platform.",
                        {"document_id": "d1", "document_name": "mlflow.pdf", "page_number": 6,
                         "chunk_id": "d1:p6:c0"}, 0.0)
    answer = RAGPipeline(FakeStore([page]), FakeGenerator(), settings(0.5)).ask("What is on page 6?")
    assert answer.grounded is True
    assert answer.citations[0].page_number == 6
