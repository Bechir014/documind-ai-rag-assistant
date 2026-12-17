import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import analytics, chat, documents
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.database.session import init_db

settings = get_settings()
configure_logging()
request_times: dict[str, deque] = defaultdict(deque)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=["http://localhost:8501"], allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"],
)


@app.middleware("http")
async def rate_limit(request: Request, call_next):
    if request.url.path == "/api/health":
        return await call_next(request)
    key = request.client.host if request.client else "unknown"
    now = time.monotonic()
    bucket = request_times[key]
    while bucket and now - bucket[0] > 60:
        bucket.popleft()
    if len(bucket) >= settings.rate_limit_per_minute:
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Try again shortly."})
    bucket.append(now)
    return await call_next(request)


@app.get("/api/health", tags=["system"])
def health():
    return {"status": "healthy", "mode": settings.environment, "llm_provider": settings.llm_provider}


app.include_router(documents.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
