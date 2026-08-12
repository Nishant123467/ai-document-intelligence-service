from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session
from app.services.related_document_service import RelatedDocumentService

from app.db.database import get_db
from app.schemas.document import (
    DocumentCreate,
    DocumentResponse,
    DocumentUpdate,
)
from app.services.document_service import DocumentService


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

service = DocumentService()
related_service = RelatedDocumentService()


@router.post(
    "",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_document(
    data: DocumentCreate,
    db: Session = Depends(get_db)
):
    return service.create_document(
        db,
        data
    )

@router.get("/{document_id}/related")
def get_related_documents(
    document_id: int,
    top_k: int = 5,
    db: Session = Depends(get_db)
):
    return related_service.get_related_documents(
        db,
        document_id,
        top_k
    )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse
)
def get_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    return service.get_document(
        db,
        document_id
    )


@router.put(
    "/{document_id}",
    response_model=DocumentResponse
)
def update_document(
    document_id: int,
    data: DocumentUpdate,
    db: Session = Depends(get_db)
):
    return service.update_document(
        db,
        document_id,
        data
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    service.delete_document(
        db,
        document_id
    )


@router.get(
    "",
    response_model=list[DocumentResponse]
)
def list_documents(
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    return service.list_documents(
        db,
        page,
        limit
    )


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    return await service.upload_document(
        db,
        file
    )





