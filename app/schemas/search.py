from typing import List

from pydantic import BaseModel, Field, field_validator


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(
        default=5,
        ge=1,
        le=5
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        """
        Validate the search query.

        Reject:
        - Empty query
        - Whitespace-only query
        """

        if not value or not value.strip():
            raise ValueError(
                "Search query cannot be empty"
            )

        return value.strip()


class SearchSource(BaseModel):
    document_id: int
    document_title: str
    chunk_id: int
    score: float
    reason: str


class SearchResponse(BaseModel):
    question: str
    answer: str
    sources: List[SearchSource]