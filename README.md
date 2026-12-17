# DocuMind AI

DocuMind AI is a local-first PDF question-answering workspace with semantic retrieval, grounded LLM generation, and page-level source traceability. It is designed as a portfolio-grade example of a maintainable RAG system—not a static dashboard or an ungrounded chatbot.

## What it solves

Long PDF collections are difficult to search and conventional chat interfaces often invent confident answers. DocuMind builds a persistent knowledge base, rejects unsupported questions, and exposes the exact document passages behind every supported answer.

## Features

- Multi-PDF upload with byte-level validation, safe storage, SHA-256 duplicate detection, scan detection, deletion, and re-indexing
- Page-aware cleaning and configurable overlapping chunks
- Local `all-MiniLM-L6-v2` embeddings and persistent cosine search in ChromaDB
- Whole-library or document-scoped retrieval with relevance threshold
- Configurable mock, OpenAI-compatible, and Ollama generation
- Prompt-injection boundary for untrusted PDF content
- Saved conversations and independently rendered page-level citations
- Real SQLite-backed ingestion, latency, question, and failure analytics
- Premium multipage Streamlit interface and documented FastAPI endpoints
- Offline unit/integration tests, evaluation runner, Docker Compose, and persistent volumes

## Architecture

```mermaid
flowchart LR
  Browser --> Streamlit --> FastAPI
  FastAPI --> SQLite[(SQLite)]
  FastAPI --> Ingestion[PDF ingestion]
  Ingestion --> Embeddings[MiniLM embeddings] --> Chroma[(ChromaDB)]
  FastAPI --> Retrieval[Thresholded retrieval] --> Chroma
  Retrieval --> LLM[Mock / OpenAI API / Ollama]
  LLM --> Citations[Answer + source excerpts]
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/RAG_PIPELINE.md](docs/RAG_PIPELINE.md), and [docs/EVALUATION.md](docs/EVALUATION.md).

## Local installation (Windows 11)

Python 3.11 is recommended. From this directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Start the API:

```powershell
python -m uvicorn app.main:app --reload
```

In a second terminal, start the UI:

```powershell
python -m streamlit run frontend/Home.py
```

Open `http://localhost:8501`. Swagger is at `http://localhost:8000/docs`. The default `mock` provider requires no API key. The first real ingestion downloads the local embedding model (roughly 90 MB).
After that first download, `HF_HUB_OFFLINE=1` can force fully offline model loading.

After the local Ollama setup, all three services can be started together on this Windows machine:

```powershell
.\scripts\start_documind.ps1
```

## LLM configuration

All settings are prefixed with `DOCUMIND_`; see `.env.example`. For an OpenAI-compatible service, set provider, model, base URL, and API key. For local Ollama, set `DOCUMIND_LLM_PROVIDER=ollama`, a model available locally, and optionally `DOCUMIND_LLM_BASE_URL=http://localhost:11434/v1`.

The application never invokes paid evaluation automatically. API usage and spending limits remain the responsibility of the configured provider account.

The verified local portfolio configuration uses `qwen2.5:3b` through Ollama. On Windows, start Ollama before the API; the first generated answer can take longer while the model is loaded into memory.

## Tests and quality

```powershell
python -m pytest -q
python -m ruff check .
```

Tests use deterministic injected embeddings to remain fast and offline while exercising real PDF parsing, Chroma persistence, metadata filtering, deletion, citation creation, refusal behavior, and API validation. Live-model and browser end-to-end checks are intentionally separate because they require a model download and running processes.

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Named volumes persist SQLite, PDFs, Chroma data, and the model cache. Stop with `docker compose down`; add `-v` only if you deliberately want to erase persisted application data.

## API

The API exposes `POST /api/documents/upload`, document list/detail/delete/re-index endpoints, `POST /api/chat/ask`, conversation list/detail/delete endpoints, `GET /api/analytics/overview`, and `GET /api/health`. Request and response schemas are visible in Swagger.

## Screenshot

![DocuMind AI overview](docs/screenshots/overview.png)

## Known limitations and future work

- Image-only PDFs are detected, but OCR is an optional future extension.
- Processing is synchronous; large multi-user deployments need a task queue and progress events.
- Rate limiting is per-process and authentication/tenant isolation are not included.
- The stored text preview is capped at 200,000 characters; the vector index still contains all chunks.
- Streamlit does not provide token streaming in the current HTTP flow.
- Future work: hybrid BM25/vector retrieval, reranking, encrypted object storage, audit logs, malware scanning, human evaluation, and a React client for richer PDF deep links.
