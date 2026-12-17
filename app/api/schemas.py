from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    file_size: int
    page_count: int
    chunk_count: int
    status: str
    error_message: str | None
    extracted_text: str | None = None
    created_at: datetime
    updated_at: datetime


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    conversation_id: str | None = None
    document_id: str | None = None


class CitationOut(BaseModel):
    document_id: str
    document_name: str
    page_number: int
    chunk_id: str
    excerpt: str
    relevance_score: float


class AskResponse(BaseModel):
    conversation_id: str
    answer: str
    citations: list[CitationOut]
    grounded: bool
    retrieval_ms: float
    response_ms: float


class MessageOut(BaseModel):
    id: str
    role: str
    content: str
    citations: list[dict] = []
    created_at: datetime


class ConversationOut(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: list[MessageOut] = []
