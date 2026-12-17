from functools import lru_cache

from app.vectorstore.chroma_store import ChromaStore


@lru_cache
def get_vector_store() -> ChromaStore:
    return ChromaStore()
