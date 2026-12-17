import json
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.models import Conversation, Document, Message, QueryMetric


class Repository:
    def __init__(self, db: Session):
        self.db = db

    def list_documents(self, search: str | None = None) -> list[Document]:
        stmt = select(Document).order_by(Document.created_at.desc())
        if search:
            stmt = stmt.where(Document.name.ilike(f"%{search}%"))
        return list(self.db.scalars(stmt))

    def get_document(self, document_id: str) -> Document | None:
        return self.db.get(Document, document_id)

    def find_document_by_hash(self, content_hash: str) -> Document | None:
        return self.db.scalar(select(Document).where(Document.content_hash == content_hash))

    def save(self, entity):
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def delete(self, entity) -> None:
        self.db.delete(entity)
        self.db.commit()

    def get_or_create_conversation(self, conversation_id: str | None, title: str) -> Conversation:
        conversation = self.db.get(Conversation, conversation_id) if conversation_id else None
        if conversation is None:
            conversation = Conversation(title=title[:200])
            self.save(conversation)
        return conversation

    def add_message(
        self, conversation_id: str, role: str, content: str, citations: list[dict] | None = None
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            citations_json=json.dumps(citations, ensure_ascii=False) if citations else None,
        )
        conversation = self.db.get(Conversation, conversation_id)
        if conversation:
            conversation.updated_at = datetime.now(UTC)
        return self.save(message)

    def list_conversations(self) -> list[Conversation]:
        return list(self.db.scalars(select(Conversation).order_by(Conversation.updated_at.desc())))

    def overview(self) -> dict:
        docs = self.db.scalar(select(func.count(Document.id))) or 0
        pages = self.db.scalar(select(func.coalesce(func.sum(Document.page_count), 0))) or 0
        chunks = self.db.scalar(select(func.coalesce(func.sum(Document.chunk_count), 0))) or 0
        questions = self.db.scalar(select(func.count(Message.id)).where(Message.role == "user")) or 0
        failed = self.db.scalar(select(func.count(QueryMetric.id)).where(QueryMetric.successful.is_(False))) or 0
        avg_retrieval = self.db.scalar(select(func.avg(QueryMetric.retrieval_ms))) or 0
        avg_response = self.db.scalar(select(func.avg(QueryMetric.response_ms))) or 0
        statuses = dict(self.db.execute(select(Document.status, func.count()).group_by(Document.status)).all())
        return {
            "total_documents": docs, "total_pages": pages, "total_chunks": chunks,
            "total_questions": questions, "failed_queries": failed,
            "avg_retrieval_ms": round(avg_retrieval, 2), "avg_response_ms": round(avg_response, 2),
            "documents_by_status": statuses,
        }
