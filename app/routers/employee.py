from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas import SearchQuery, SearchResponse
from app.services.auth_service import get_current_user
from app.services.search_service import search_documents

router = APIRouter(prefix="/api/employee", tags=["Employee"])


@router.post("/search", response_model=SearchResponse)
def search(
    payload: SearchQuery,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    return search_documents(db, payload.query, payload.top_k)
