from sqlalchemy.orm import Session

from app.models.document import Document


class DocumentRepository:

    def create(
        self,
        db: Session,
        document: Document
    ) -> Document:

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    def get_by_id(
        self,
        db: Session,
        document_id: int
    ) -> Document | None:

        return (
            db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

    def get_all(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20
    ) -> list[Document]:

        return (
            db.query(Document)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update(
        self,
        db: Session,
        document: Document
    ) -> Document:

        db.commit()
        db.refresh(document)

        return document

    def delete(
        self,
        db: Session,
        document: Document
    ) -> None:

        db.delete(document)
        db.commit()

    def get_by_content_hash(
    self,
    db: Session,
    content_hash: str
    ) -> Document | None:
        
        return (
        db.query(Document)
        .filter(
            Document.content_hash == content_hash
        )
        .first()
    )