from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.repository import Repository
from app.database.session import get_db

router = APIRouter(tags=["analytics"])


@router.get("/analytics/overview")
def analytics_overview(db: Session = Depends(get_db)):
    return Repository(db).overview()
