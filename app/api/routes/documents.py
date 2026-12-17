from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_vector_store
from app.api.schemas import DocumentOut
from app.database.repository import Repository
from app.database.session import get_db
from app.services.document_service import DocumentService, DuplicateDocumentError
from app.vectorstore.chroma_store import ChromaStore

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...), db: Session = Depends(get_db), store: ChromaStore = Depends(get_vector_store)
):
    content = await file.read()
    try:
        return DocumentService(db, store).ingest(file.filename or "document.pdf", content)
    except DuplicateDocumentError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("", response_model=list[DocumentOut])
def list_documents(search: str | None = Query(None, max_length=100), db: Session = Depends(get_db)):
    return Repository(db).list_documents(search)


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: str, db: Session = Depends(get_db)):
    document = Repository(db).get_document(document_id)
    if not document:
        raise HTTPException(404, "Document not found.")
    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: str, db: Session = Depends(get_db), store: ChromaStore = Depends(get_vector_store)):
    document = Repository(db).get_document(document_id)
    if not document:
        raise HTTPException(404, "Document not found.")
    DocumentService(db, store).delete(document)


@router.post("/{document_id}/reindex", response_model=DocumentOut)
def reindex_document(document_id: str, db: Session = Depends(get_db), store: ChromaStore = Depends(get_vector_store)):
    document = Repository(db).get_document(document_id)
    if not document:
        raise HTTPException(404, "Document not found.")
    try:
        return DocumentService(db, store).reindex(document)
    except FileNotFoundError as exc:
        raise HTTPException(409, str(exc)) from exc
