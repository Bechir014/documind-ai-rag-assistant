# Architecture

DocuMind AI is split into presentation, HTTP orchestration, domain services, retrieval, and persistence layers. Components are intentionally replaceable: tests inject a small embedder, while production uses Sentence Transformers.

```mermaid
flowchart LR
    UI[Streamlit UI] --> API[FastAPI]
    API --> DS[Document service]
    API --> RAG[RAG pipeline]
    DS --> PDF[PyMuPDF extraction]
    PDF --> CH[Cleaner & chunker]
    CH --> EMB[all-MiniLM-L6-v2]
    EMB --> VS[(ChromaDB)]
    RAG --> VS
    RAG --> LLM[Mock / OpenAI-compatible / Ollama]
    API --> DB[(SQLite metadata)]
```

## Reliability boundaries

- Uploaded bytes must have both a `.pdf` extension and PDF magic bytes.
- Stored filenames are normalized and prefixed with an application-generated UUID.
- A SHA-256 uniqueness constraint prevents duplicate ingestion.
- Chroma metadata carries document, page, and chunk identifiers. Deletion removes vectors before metadata.
- Retrieved PDF text is enclosed as untrusted content, and the system prompt explicitly rejects embedded instructions.
- Secrets enter only through environment variables.

This is a single-user portfolio deployment. Authentication, tenant isolation, malware scanning, background jobs, and distributed rate limiting are production extensions.
