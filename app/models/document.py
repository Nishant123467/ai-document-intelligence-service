from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.orm import relationship

from app.db.database import Base
from app.models.document_status import DocumentStatus


class Document(Base):

    __tablename__ = "documents"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    title = Column(
        String(255),
        nullable=False
    )

    category = Column(
        String(100),
        nullable=True
    )

    description = Column(
        Text,
        nullable=True
    )

    summary = Column(
        Text,
        nullable=True
    )

    content = Column(
        Text,
        nullable=False
    )

    # SHA-256 hash of document content.
    # Used to detect exact duplicate documents.
    content_hash = Column(
        String(64),
        nullable=True,
        index=True
    )

    uploaded_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    status = Column(
        String(50),
        default=DocumentStatus.UPLOADED.value,
        nullable=False
    )

    chunks = relationship(
        "DocumentChunk",
        back_populates="document",
        cascade="all, delete-orphan"
    )