from pydantic import BaseModel
from typing import List


class RelatedDocument(BaseModel):
    document_id: int
    title: str
    score: float
    reason: str


class RelatedDocumentsResponse(BaseModel):
    document_id: int
    related_documents: List[RelatedDocument]