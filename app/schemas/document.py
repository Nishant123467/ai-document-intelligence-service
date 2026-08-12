from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):

    title: str = Field(
        ...,
        min_length=1,
        max_length=255
    )

    category: str | None = None

    description: str | None = None

    content: str = Field(
        ...,
        min_length=1
    )


class DocumentUpdate(BaseModel):

    title: str | None = Field(
        None,
        min_length=1,
        max_length=255
    )

    category: str | None = None

    description: str | None = None

    content: str | None = Field(
        None,
        min_length=1
    )


class DocumentResponse(BaseModel):

    id: int

    title: str

    category: str | None

    description: str | None

    summary: str | None

    content: str

    uploaded_at: datetime

    status: str

    model_config = ConfigDict(
        from_attributes=True
    )