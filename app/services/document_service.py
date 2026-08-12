# app/services/document_service.py

import hashlib
import logging
import time
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.document_status import DocumentStatus

from app.repositories.document_repository import DocumentRepository
from app.repositories.document_chunk_repository import DocumentChunkRepository

from app.schemas.document import (
    DocumentCreate,
    DocumentUpdate,
)

from app.services.file_service import (
    validate_file,
    extract_text,
)

from app.services.chunking_service import ChunkingService
from app.services.vector_service import VectorService
from app.services.llm_service import LLMService

from app.core.exceptions import (
    AppException,
    InvalidInputException,
    EmptyDocumentException,
    DuplicateDocumentException,
    AIServiceException,
    DatabaseException,
)

logger = logging.getLogger(__name__)


class DocumentService:

    def __init__(self):

        self.repository = DocumentRepository()

        self.chunk_repository = DocumentChunkRepository()

        self.chunking_service = ChunkingService()

        self.vector_service = VectorService()

        self.llm_service = LLMService()

    # =========================================================
    # GENERATE CONTENT HASH
    # =========================================================

    @staticmethod
    def _generate_content_hash(content: str) -> str:
        """
        Generate SHA-256 hash for document content.

        The hash is used to detect exact duplicate documents.
        """

        return hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()

    # =========================================================
    # RULE-BASED CATEGORY FALLBACK
    # =========================================================

    @staticmethod
    def _fallback_category(content: str) -> str:
        """
        Assign a document category using simple keyword rules.

        This method is used when the AI category generation
        service is unavailable after retries.
        """

        content_lower = content.lower()

        # -----------------------------------------------------
        # Lab Report
        # -----------------------------------------------------

        lab_keywords = [
            "hba1c",
            "blood glucose",
            "glucose level",
            "blood test",
            "lab result",
            "laboratory",
            "test result",
            "hemoglobin",
            "cholesterol",
            "creatinine",
            "blood pressure reading",
        ]

        if any(
            keyword in content_lower
            for keyword in lab_keywords
        ):
            return "Lab Report"

        # -----------------------------------------------------
        # Prescription
        # -----------------------------------------------------

        prescription_keywords = [
            "prescription",
            "dosage",
            "dose",
            "tablet",
            "capsule",
            "medication",
            "medicine",
            "take once daily",
            "take twice daily",
        ]

        if any(
            keyword in content_lower
            for keyword in prescription_keywords
        ):
            return "Prescription"

        # -----------------------------------------------------
        # Clinical
        # -----------------------------------------------------

        clinical_keywords = [
            "patient",
            "diagnosis",
            "symptoms",
            "clinical",
            "medical history",
            "treatment",
            "chief complaint",
            "physical examination",
        ]

        if any(
            keyword in content_lower
            for keyword in clinical_keywords
        ):
            return "Clinical"

        # -----------------------------------------------------
        # Medical
        # -----------------------------------------------------

        medical_keywords = [
            "medical",
            "disease",
            "condition",
            "health",
            "hospital",
            "doctor",
            "healthcare",
        ]

        if any(
            keyword in content_lower
            for keyword in medical_keywords
        ):
            return "Medical"

        # -----------------------------------------------------
        # Default category
        # -----------------------------------------------------

        return "Other"

    # =========================================================
    # CHECK DUPLICATE DOCUMENT
    # =========================================================

    def _check_duplicate_document(
        self,
        db: Session,
        content_hash: str,
        exclude_document_id: int | None = None
    ) -> None:

        """
        Check whether a document with the same content hash
        already exists.
        """

        try:

            existing_document = (
                self.repository.get_by_content_hash(
                    db,
                    content_hash
                )
            )

        except SQLAlchemyError as exc:

            raise DatabaseException(
                message="Unable to check document uniqueness"
            ) from exc

        if (
            existing_document
            and existing_document.id != exclude_document_id
        ):

            raise DuplicateDocumentException(
                message="Duplicate document already exists"
            )

    # =========================================================
    # PROCESS DOCUMENT CHUNKS
    # =========================================================

    def _process_chunks(
        self,
        db: Session,
        document: Document
    ) -> None:

        try:

            chunks = self.chunking_service.split_text(
                document.content
            )

            if not chunks:

                raise EmptyDocumentException(
                    message="Document does not contain usable content"
                )

            logger.info(
                "Document chunking completed | "
                "document_id=%s | chunks=%s",
                document.id,
                len(chunks)
            )

            for index, content in enumerate(chunks):

                chunk = DocumentChunk(
                    document_id=document.id,
                    chunk_index=index,
                    content=content
                )

                chunk = self.chunk_repository.create(
                    db,
                    chunk
                )

                self.vector_service.add_chunk(
                    chunk.id,
                    chunk.content
                )

            logger.info(
                "Document chunks and vectors processed | "
                "document_id=%s | chunks=%s",
                document.id,
                len(chunks)
            )

        except AppException:
            raise

        except SQLAlchemyError as exc:

            raise DatabaseException(
                message="Failed to store document chunks"
            ) from exc

        except Exception as exc:

            raise InvalidInputException(
                message="Failed to process document content"
            ) from exc

    # =========================================================
    # AI PROCESSING
    # =========================================================

    def _process_ai_metadata(
        self,
        document: Document
    ) -> None:

        """
        Generate AI summary and category.

        AI category generation uses a rule-based fallback
        if the AI service is unavailable.

        Structured timing logs are generated for:
        - Total AI processing
        - Summary generation
        - Category generation
        - Rule-based fallback
        - AI failures
        """

        ai_start_time = time.perf_counter()

        logger.info(
            "AI processing started | document_id=%s",
            document.id
        )

        # -----------------------------------------------------
        # Generate AI summary
        # -----------------------------------------------------

        summary_start_time = time.perf_counter()

        logger.info(
            "AI summary generation started | "
            "document_id=%s",
            document.id
        )

        try:

            document.summary = (
                self.llm_service.generate_summary(
                    document.content
                )
            )

        except Exception as exc:

            summary_duration = (
                time.perf_counter()
                - summary_start_time
            )

            logger.error(
                "AI summary generation failed | "
                "document_id=%s | "
                "duration=%.4fs | "
                "error=%s",
                document.id,
                summary_duration,
                str(exc),
                exc_info=True
            )

            # Summary is an AI-generated metadata field.
            # If summary generation fails, we currently
            # propagate the AI failure.

            raise AIServiceException(
                message="AI service failed while generating document summary"
            ) from exc

        summary_duration = (
            time.perf_counter()
            - summary_start_time
        )

        logger.info(
            "AI summary generation completed | "
            "document_id=%s | duration=%.4fs",
            document.id,
            summary_duration
        )

        # -----------------------------------------------------
        # Generate AI category
        # -----------------------------------------------------

        category_start_time = time.perf_counter()

        logger.info(
            "AI category generation started | "
            "document_id=%s",
            document.id
        )

        try:

            document.category = (
                self.llm_service.generate_category(
                    document.content
                )
            )

            category_duration = (
                time.perf_counter()
                - category_start_time
            )

            logger.info(
                "AI category generation completed | "
                "document_id=%s | "
                "category=%s | "
                "duration=%.4fs",
                document.id,
                document.category,
                category_duration
            )

        except AIServiceException as exc:

            category_duration = (
                time.perf_counter()
                - category_start_time
            )

            logger.warning(
                "AI category generation failed | "
                "document_id=%s | "
                "duration=%.4fs | "
                "using rule-based fallback | "
                "error=%s",
                document.id,
                category_duration,
                str(exc)
            )

            # -------------------------------------------------
            # Rule-based fallback
            # -------------------------------------------------

            fallback_start_time = time.perf_counter()

            document.category = (
                self._fallback_category(
                    document.content
                )
            )

            fallback_duration = (
                time.perf_counter()
                - fallback_start_time
            )

            logger.info(
                "Rule-based category fallback completed | "
                "document_id=%s | "
                "category=%s | "
                "duration=%.4fs",
                document.id,
                document.category,
                fallback_duration
            )

        except Exception as exc:

            category_duration = (
                time.perf_counter()
                - category_start_time
            )

            logger.error(
                "Unexpected category generation error | "
                "document_id=%s | "
                "duration=%.4fs | "
                "error=%s",
                document.id,
                category_duration,
                str(exc),
                exc_info=True
            )

            # Even for an unexpected category error,
            # use the rule-based fallback so that the
            # document can continue processing.

            fallback_start_time = time.perf_counter()

            document.category = (
                self._fallback_category(
                    document.content
                )
            )

            fallback_duration = (
                time.perf_counter()
                - fallback_start_time
            )

            logger.info(
                "Rule-based category fallback completed | "
                "document_id=%s | "
                "category=%s | "
                "duration=%.4fs",
                document.id,
                document.category,
                fallback_duration
            )

        # -----------------------------------------------------
        # Total AI processing duration
        # -----------------------------------------------------

        total_ai_duration = (
            time.perf_counter()
            - ai_start_time
        )

        logger.info(
            "AI processing completed | "
            "document_id=%s | "
            "summary_duration=%.4fs | "
            "category_duration=%.4fs | "
            "total_duration=%.4fs",
            document.id,
            summary_duration,
            category_duration,
            total_ai_duration
        )

    # =========================================================
    # CREATE DOCUMENT
    # =========================================================

    def create_document(
        self,
        db: Session,
        data: DocumentCreate
    ) -> Document:

        if not data.title or not data.title.strip():

            raise InvalidInputException(
                message="Document title cannot be empty"
            )

        if not data.content or not data.content.strip():

            raise EmptyDocumentException(
                message="Document content cannot be empty"
            )

        content_hash = self._generate_content_hash(
            data.content
        )

        self._check_duplicate_document(
            db,
            content_hash
        )

        document = Document(
            title=data.title,
            category=data.category,
            description=data.description,
            content=data.content,
            content_hash=content_hash,
            status=DocumentStatus.PROCESSING.value
        )

        try:

            document = self.repository.create(
                db,
                document
            )

        except SQLAlchemyError as exc:

            raise DatabaseException(
                message="Failed to save document"
            ) from exc

        try:

            self._process_chunks(
                db,
                document
            )

            self._process_ai_metadata(
                document
            )

            document.status = (
                DocumentStatus.PROCESSED.value
            )

            document = self.repository.update(
                db,
                document
            )

            logger.info(
                "Document processing completed | "
                "document_id=%s",
                document.id
            )

            return document

        except AppException:

            document.status = (
                DocumentStatus.FAILED.value
            )

            try:

                self.repository.update(
                    db,
                    document
                )

            except Exception:

                logger.exception(
                    "Failed to update document status to FAILED | "
                    "document_id=%s",
                    document.id
                )

            raise

        except Exception as exc:

            document.status = (
                DocumentStatus.FAILED.value
            )

            try:

                self.repository.update(
                    db,
                    document
                )

            except Exception:

                logger.exception(
                    "Failed to update document status to FAILED | "
                    "document_id=%s",
                    document.id
                )

            raise DatabaseException(
                message="Unexpected error while processing document"
            ) from exc

    # =========================================================
    # UPLOAD DOCUMENT
    # =========================================================

    async def upload_document(
        self,
        db: Session,
        file: UploadFile
    ) -> Document:

        if not file or not file.filename:

            raise InvalidInputException(
                message="A valid document file is required"
            )

        try:

            validate_file(file)

        except AppException:
            raise

        except Exception as exc:

            raise InvalidInputException(
                message="Invalid document file"
            ) from exc

        try:

            text = await extract_text(file)

        except Exception as exc:

            raise InvalidInputException(
                message="Unable to extract text from document"
            ) from exc

        if not text or not text.strip():

            raise EmptyDocumentException(
                message="Document is empty"
            )

        content_hash = self._generate_content_hash(
            text
        )

        self._check_duplicate_document(
            db,
            content_hash
        )

        title = Path(file.filename).stem

        if not title:

            raise InvalidInputException(
                message="Unable to determine document title"
            )

        document = Document(
            title=title,
            category=None,
            description=None,
            summary=None,
            content=text,
            content_hash=content_hash,
            status=DocumentStatus.PROCESSING.value
        )

        try:

            document = self.repository.create(
                db,
                document
            )

        except SQLAlchemyError as exc:

            raise DatabaseException(
                message="Failed to save uploaded document"
            ) from exc

        try:

            self._process_chunks(
                db,
                document
            )

            self._process_ai_metadata(
                document
            )

            document.status = (
                DocumentStatus.PROCESSED.value
            )

            document = self.repository.update(
                db,
                document
            )

            logger.info(
                "Uploaded document processing completed | "
                "document_id=%s",
                document.id
            )

            return document

        except AppException:

            document.status = (
                DocumentStatus.FAILED.value
            )

            try:

                self.repository.update(
                    db,
                    document
                )

            except Exception:

                logger.exception(
                    "Failed to update uploaded document status "
                    "to FAILED | document_id=%s",
                    document.id
                )

            raise

        except Exception as exc:

            document.status = (
                DocumentStatus.FAILED.value
            )

            try:

                self.repository.update(
                    db,
                    document
                )

            except Exception:

                logger.exception(
                    "Failed to update uploaded document status "
                    "to FAILED | document_id=%s",
                    document.id
                )

            raise DatabaseException(
                message=(
                    "Unexpected error while processing "
                    "uploaded document"
                )
            ) from exc

    # =========================================================
    # GET DOCUMENT
    # =========================================================

    def get_document(
        self,
        db: Session,
        document_id: int
    ) -> Document:

        if document_id <= 0:

            raise InvalidInputException(
                message="Document ID must be greater than 0"
            )

        try:

            document = self.repository.get_by_id(
                db,
                document_id
            )

        except SQLAlchemyError as exc:

            raise DatabaseException(
                message="Unable to retrieve document"
            ) from exc

        if not document:

            raise AppException(
                message="Document not found",
                status_code=404
            )

        return document

    # =========================================================
    # UPDATE DOCUMENT
    # =========================================================

    def update_document(
        self,
        db: Session,
        document_id: int,
        data: DocumentUpdate
    ) -> Document:

        document = self.get_document(
            db,
            document_id
        )

        update_data = data.model_dump(
            exclude_unset=True
        )

        if not update_data:

            raise InvalidInputException(
                message="No fields provided for update"
            )

        content_changed = "content" in update_data

        if content_changed:

            new_content = update_data["content"]

            if not new_content or not new_content.strip():

                raise EmptyDocumentException(
                    message="Document content cannot be empty"
                )

            new_content_hash = (
                self._generate_content_hash(
                    new_content
                )
            )

            self._check_duplicate_document(
                db,
                new_content_hash,
                exclude_document_id=document.id
            )

            try:

                old_chunks = (
                    self.chunk_repository.get_by_document_id(
                        db,
                        document.id
                    )
                )

            except SQLAlchemyError as exc:

                raise DatabaseException(
                    message=(
                        "Unable to retrieve existing "
                        "document chunks"
                    )
                ) from exc

            try:

                for chunk in old_chunks:

                    self.vector_service.delete_chunk(
                        chunk.id
                    )

            except Exception as exc:

                raise DatabaseException(
                    message="Unable to remove old document vectors"
                ) from exc

            try:

                self.chunk_repository.delete_by_document_id(
                    db,
                    document.id
                )

            except SQLAlchemyError as exc:

                raise DatabaseException(
                    message="Unable to remove old document chunks"
                ) from exc

            document.content_hash = new_content_hash

            document.status = (
                DocumentStatus.PROCESSING.value
            )

        for field, value in update_data.items():

            setattr(
                document,
                field,
                value
            )

        try:

            document = self.repository.update(
                db,
                document
            )

        except SQLAlchemyError as exc:

            raise DatabaseException(
                message="Failed to update document"
            ) from exc

        if content_changed:

            try:

                self._process_chunks(
                    db,
                    document
                )

                self._process_ai_metadata(
                    document
                )

                document.status = (
                    DocumentStatus.PROCESSED.value
                )

                document = self.repository.update(
                    db,
                    document
                )

                logger.info(
                    "Document reprocessing completed | "
                    "document_id=%s",
                    document.id
                )

            except AppException:

                document.status = (
                    DocumentStatus.FAILED.value
                )

                try:

                    self.repository.update(
                        db,
                        document
                    )

                except Exception:

                    logger.exception(
                        "Failed to update document status "
                        "to FAILED | document_id=%s",
                        document.id
                    )

                raise

            except Exception as exc:

                document.status = (
                    DocumentStatus.FAILED.value
                )

                try:

                    self.repository.update(
                        db,
                        document
                    )

                except Exception:

                    logger.exception(
                        "Failed to update document status "
                        "to FAILED | document_id=%s",
                        document.id
                    )

                raise DatabaseException(
                    message="Document reprocessing failed"
                ) from exc

        return document

    # =========================================================
    # DELETE DOCUMENT
    # =========================================================

    def delete_document(
        self,
        db: Session,
        document_id: int
    ) -> None:

        document = self.get_document(
            db,
            document_id
        )

        try:

            chunks = (
                self.chunk_repository.get_by_document_id(
                    db,
                    document_id
                )
            )

        except SQLAlchemyError as exc:

            raise DatabaseException(
                message="Unable to retrieve document chunks"
            ) from exc

        try:

            for chunk in chunks:

                self.vector_service.delete_chunk(
                    chunk.id
                )

        except Exception as exc:

            raise DatabaseException(
                message="Unable to remove document vectors"
            ) from exc

        try:

            self.repository.delete(
                db,
                document
            )

        except SQLAlchemyError as exc:

            raise DatabaseException(
                message="Failed to delete document"
            ) from exc

        logger.info(
            "Document deleted successfully | document_id=%s",
            document_id
        )

    # =========================================================
    # LIST DOCUMENTS
    # =========================================================

    def list_documents(
        self,
        db: Session,
        page: int = 1,
        limit: int = 20
    ) -> list[Document]:

        if page < 1:

            raise InvalidInputException(
                message="Page must be greater than 0"
            )

        if limit < 1 or limit > 100:

            raise InvalidInputException(
                message="Limit must be between 1 and 100"
            )

        skip = (page - 1) * limit

        try:

            documents = self.repository.get_all(
                db,
                skip=skip,
                limit=limit
            )

            logger.info(
                "Documents retrieved | "
                "page=%s | limit=%s | count=%s",
                page,
                limit,
                len(documents)
            )

            return documents

        except SQLAlchemyError as exc:

            raise DatabaseException(
                message="Unable to retrieve documents"
            ) from exc