import logging

from sqlalchemy.orm import Session

from app.services.rag_service import RAGService


logger = logging.getLogger(__name__)


class DocumentSearchTool:

    def __init__(self):

        self.rag_service = RAGService()

        logger.info(
            "DocumentSearchTool initialized"
        )

    # =========================================================
    # RUN DOCUMENT SEARCH
    # =========================================================
    #
    # IMPORTANT:
    #
    # The Agent should receive document evidence, not a
    # pre-generated answer.
    #
    # Therefore we call:
    #
    # RAGService.retrieve_documents()
    #
    # instead of:
    #
    # RAGService.ask_question()
    #
    # Flow:
    #
    # AgentService
    #      ↓
    # DocumentSearchTool
    #      ↓
    # RAGService.retrieve_documents()
    #      ↓
    # Embedding
    #      ↓
    # FAISS
    #      ↓
    # Document evidence
    #      ↓
    # AgentService
    #      ↓
    # Agent LLM
    #      ↓
    # Final answer
    #
    # =========================================================

    def run(
        self,
        db: Session,
        question: str,
        top_k: int = 5
    ):

        logger.info(
            "DocumentSearchTool called | question=%s | top_k=%s",
            question,
            top_k
        )

        # =====================================================
        # RETRIEVE DOCUMENT EVIDENCE
        # =====================================================

        result = self.rag_service.retrieve_documents(
            db=db,
            question=question,
            top_k=top_k
        )

        logger.info(
            "DocumentSearchTool completed | "
            "documents=%s",
            len(
                result.get(
                    "documents",
                    []
                )
            )
        )

        return result