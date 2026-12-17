from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="DOCUMIND_", extra="ignore")

    app_name: str = "DocuMind AI"
    environment: Literal["development", "test", "production"] = "development"
    data_dir: Path = Path("data")
    database_url: str = "sqlite:///data/documind.db"
    max_file_size_mb: int = Field(25, ge=1, le=200)
    chunk_size: int = Field(900, ge=200, le=4000)
    chunk_overlap: int = Field(150, ge=0, le=1000)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_device: str = "cpu"
    top_k: int = Field(5, ge=1, le=20)
    relevance_threshold: float = Field(0.25, ge=0, le=1)
    llm_provider: Literal["mock", "openai", "ollama"] = "mock"
    llm_model: str = "gpt-4o-mini"
    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str | None = None
    llm_timeout_seconds: float = 60
    rate_limit_per_minute: int = Field(30, ge=1, le=1000)
    frontend_api_url: str = "http://localhost:8000"

    @property
    def upload_dir(self) -> Path:
        return self.data_dir / "uploads"

    @property
    def chroma_dir(self) -> Path:
        return self.data_dir / "chroma"

    def ensure_directories(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.chroma_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    return settings
