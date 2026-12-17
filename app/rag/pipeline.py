import re
import time
from dataclasses import asdict, dataclass

from app.core.config import Settings, get_settings
from app.rag.generator import Generator
from app.rag.prompt_builder import build_prompt
from app.vectorstore.chroma_store import ChromaStore


@dataclass(frozen=True)
class Citation:
    document_id: str
    document_name: str
    page_number: int
    chunk_id: str
    excerpt: str
    relevance_score: float


@dataclass(frozen=True)
class RAGResponse:
    answer: str
    citations: list[Citation]
    retrieval_ms: float
    response_ms: float
    grounded: bool


class RAGPipeline:
    def __init__(self, store: ChromaStore, generator: Generator | None = None, settings: Settings | None = None):
        self.store = store
        self.settings = settings or get_settings()
        self.generator = generator or Generator(self.settings)

    def ask(self, question: str, document_id: str | None = None) -> RAGResponse:
        question = " ".join(question.split()).strip()
        if len(question) < 3:
            raise ValueError("Question must contain at least 3 characters.")
        started = time.perf_counter()
        summary_request = self._is_summary_request(question)
        requested_page = self._requested_page(question)
        if requested_page is not None:
            results = self.store.page_chunks(requested_page, document_id)
        elif summary_request:
            results = self.store.representative_chunks(self.settings.top_k, document_id)
        else:
            results = self.store.search(question, self.settings.top_k, document_id)
            results = self._include_continuation_pages(results)
        retrieval_ms = (time.perf_counter() - started) * 1000
        relevant = results if summary_request or requested_page is not None else [
            item for item in results if item.score >= self.settings.relevance_threshold
        ]
        if not relevant:
            answer = "I could not find this information in the available documents."
            return RAGResponse(answer, [], retrieval_ms, (time.perf_counter() - started) * 1000, False)
        citations = [
            Citation(
                document_id=item.metadata["document_id"], document_name=item.metadata["document_name"],
                page_number=int(item.metadata["page_number"]), chunk_id=item.metadata["chunk_id"],
                excerpt=item.text[:500], relevance_score=round(item.score, 4),
            )
            for item in relevant
        ]
        messages = build_prompt(question, relevant)
        source_texts = [item.text for item in relevant]
        if summary_request and hasattr(self.generator, "generate_summary"):
            answer = self.generator.generate_summary(messages, source_texts)
        else:
            answer = self.generator.generate(messages, source_texts)
        return RAGResponse(answer, citations, retrieval_ms, (time.perf_counter() - started) * 1000, True)

    def _include_continuation_pages(self, results: list) -> list:
        """Add the following page for the strongest hits.

        Slides and PDFs frequently introduce a list at the bottom of one page and
        enumerate it on the next. Including a small continuation window prevents
        the generator from seeing the introduction without the supporting facts.
        """
        expanded = list(results)
        seen = {item.metadata["chunk_id"] for item in expanded}
        for item in results[:2]:
            next_page = int(item.metadata["page_number"]) + 1
            document_id = item.metadata["document_id"]
            for neighbor in self.store.page_chunks(next_page, document_id):
                chunk_id = neighbor.metadata["chunk_id"]
                if chunk_id in seen:
                    continue
                expanded.append(
                    type(neighbor)(
                        neighbor.text,
                        neighbor.metadata,
                        max(0.0, item.score - 0.01),
                    )
                )
                seen.add(chunk_id)
        return expanded

    @staticmethod
    def _is_summary_request(question: str) -> bool:
        normalized = question.casefold()
        keywords = ("summarize", "summary", "overview", "résume", "resum", "synthèse", "synthese")
        return any(keyword in normalized for keyword in keywords)

    @staticmethod
    def _requested_page(question: str) -> int | None:
        match = re.search(
            r"\b(?:page|slide|question)\s*(?:number|n[°o])?\s*(\d{1,4})\b",
            question.casefold(),
        )
        return int(match.group(1)) if match else None


def citations_as_dict(citations: list[Citation]) -> list[dict]:
    return [asdict(item) for item in citations]
