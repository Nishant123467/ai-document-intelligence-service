from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.search import SearchRequest, SearchResponse
from app.services.rag_service import RAGService

router = APIRouter(
    prefix="/documents/search",
    tags=["Search"]
)

service = RAGService()


@router.post("", response_model=SearchResponse)
def search_documents(
    data: SearchRequest,
    db: Session = Depends(get_db)
):
    return service.ask_question(
        db,
        data.query,
        data.top_k
    )