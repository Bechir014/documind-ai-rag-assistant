from dataclasses import dataclass

import chromadb

from app.core.config import get_settings
from app.embeddings.embedding_service import Embedder, get_embedder
from app.ingestion.chunker import TextChunk


@dataclass(frozen=True)
class SearchResult:
    text: str
    metadata: dict
    score: float


class ChromaStore:
    def __init__(self, embedder: Embedder | None = None, path: str | None = None):
        settings = get_settings()
        self.embedder = embedder or get_embedder()
        self.client = chromadb.PersistentClient(path=path or str(settings.chroma_dir))
        self.collection = self.client.get_or_create_collection(
            "document_chunks", metadata={"hnsw:space": "cosine"}
        )

    def add_chunks(self, chunks: list[TextChunk]) -> None:
        if not chunks:
            return
        texts = [chunk.chunk_text for chunk in chunks]
        self.collection.upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            documents=texts,
            metadatas=[chunk.metadata() for chunk in chunks],
            embeddings=self.embedder.embed(texts),
        )

    def search(self, query: str, top_k: int, document_id: str | None = None) -> list[SearchResult]:
        if self.collection.count() == 0:
            return []
        kwargs = {"where": {"document_id": document_id}} if document_id else {}
        result = self.collection.query(
            query_embeddings=self.embedder.embed([query]), n_results=min(top_k, self.collection.count()), **kwargs
        )
        return [
            SearchResult(text, metadata, max(0.0, 1.0 - float(distance)))
            for text, metadata, distance in zip(
                result["documents"][0], result["metadatas"][0], result["distances"][0], strict=True
            )
        ]

    def representative_chunks(self, limit: int, document_id: str | None = None) -> list[SearchResult]:
        """Return evenly distributed passages for whole-document tasks such as summaries."""
        if self.collection.count() == 0:
            return []
        kwargs = {"where": {"document_id": document_id}} if document_id else {}
        result = self.collection.get(include=["documents", "metadatas"], **kwargs)
        documents = result.get("documents") or []
        metadatas = result.get("metadatas") or []
        if not documents:
            return []
        ordered = sorted(
            zip(documents, metadatas, strict=True),
            key=lambda item: (item[1]["document_name"], int(item[1]["page_number"]), item[1]["chunk_id"]),
        )
        count = min(limit, len(ordered))
        indexes = [round(index * (len(ordered) - 1) / max(1, count - 1)) for index in range(count)]
        return [SearchResult(ordered[index][0], ordered[index][1], 1.0) for index in indexes]

    def page_chunks(self, page_number: int, document_id: str | None = None) -> list[SearchResult]:
        conditions = [{"page_number": page_number}]
        if document_id:
            conditions.append({"document_id": document_id})
        where = conditions[0] if len(conditions) == 1 else {"$and": conditions}
        result = self.collection.get(where=where, include=["documents", "metadatas"])
        return [
            SearchResult(text, metadata, 1.0)
            for text, metadata in zip(result.get("documents") or [], result.get("metadatas") or [], strict=True)
        ]

    def delete_document(self, document_id: str) -> None:
        self.collection.delete(where={"document_id": document_id})
