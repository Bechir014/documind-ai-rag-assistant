import json

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_vector_store
from app.api.schemas import AskRequest, AskResponse, ConversationOut
from app.database.models import QueryMetric
from app.database.repository import Repository
from app.database.session import get_db
from app.rag.generator import LLMUnavailableError
from app.rag.pipeline import RAGPipeline, citations_as_dict
from app.vectorstore.chroma_store import ChromaStore

router = APIRouter(tags=["chat"])


def serialize_conversation(item) -> dict:
    return {
        "id": item.id, "title": item.title, "created_at": item.created_at, "updated_at": item.updated_at,
        "messages": [
            {"id": m.id, "role": m.role, "content": m.content,
             "citations": json.loads(m.citations_json) if m.citations_json else [], "created_at": m.created_at}
            for m in item.messages
        ],
    }


@router.post("/chat/ask", response_model=AskResponse)
def ask(request: AskRequest, db: Session = Depends(get_db), store: ChromaStore = Depends(get_vector_store)):
    repo = Repository(db)
    if request.document_id and not repo.get_document(request.document_id):
        raise HTTPException(404, "Document not found.")
    conversation = repo.get_or_create_conversation(request.conversation_id, request.question)
    repo.add_message(conversation.id, "user", request.question)
    metric = QueryMetric(conversation_id=conversation.id)
    try:
        result = RAGPipeline(store).ask(request.question, request.document_id)
        citations = citations_as_dict(result.citations)
        repo.add_message(conversation.id, "assistant", result.answer, citations)
        metric.retrieval_ms = result.retrieval_ms
        metric.response_ms = result.response_ms
        metric.retrieved_chunks = len(citations)
        repo.save(metric)
        return {"conversation_id": conversation.id, "answer": result.answer, "citations": citations,
                "grounded": result.grounded, "retrieval_ms": result.retrieval_ms, "response_ms": result.response_ms}
    except LLMUnavailableError as exc:
        metric.successful = False
        metric.error_type = "llm_unavailable"
        repo.save(metric)
        raise HTTPException(503, str(exc)) from exc


@router.get("/conversations", response_model=list[ConversationOut])
def list_conversations(db: Session = Depends(get_db)):
    return [serialize_conversation(item) for item in Repository(db).list_conversations()]


@router.get("/conversations/{conversation_id}", response_model=ConversationOut)
def get_conversation(conversation_id: str, db: Session = Depends(get_db)):
    conversation = db.get(__import__("app.database.models", fromlist=["Conversation"]).Conversation, conversation_id)
    if not conversation:
        raise HTTPException(404, "Conversation not found.")
    return serialize_conversation(conversation)


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(conversation_id: str, db: Session = Depends(get_db)):
    from app.database.models import Conversation
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(404, "Conversation not found.")
    Repository(db).delete(conversation)
    return Response(status_code=204)
