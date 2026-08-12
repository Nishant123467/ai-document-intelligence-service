import logging
import time

from sqlalchemy.orm import Session

from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore

from app.repositories.document_chunk_repository import (
    DocumentChunkRepository
)

from app.repositories.document_repository import (
    DocumentRepository
)

from app.services.llm_service import LLMService


logger = logging.getLogger(__name__)


class RAGService:

    def __init__(self):

        self.embedding_service = EmbeddingService()

        self.vector_store = VectorStore()

        self.chunk_repository = DocumentChunkRepository()

        self.document_repository = DocumentRepository()

        self.llm_service = LLMService()

        logger.info(
            "RAGService initialized"
        )

    # =========================================================
    # ASK QUESTION
    # =========================================================

    def ask_question(
        self,
        db: Session,
        question: str,
        top_k: int = 5
    ) -> dict:

        # -----------------------------------------------------
        # Start search latency timer
        # -----------------------------------------------------

        search_start_time = time.perf_counter()

        logger.info(
            "Search started | top_k=%s",
            top_k
        )

        logger.info(
            "RAG question received | question=%s | top_k=%s",
            question,
            top_k
        )

        # -----------------------------------------------------
        # 1. Validate query
        # -----------------------------------------------------

        if not question or not question.strip():

            search_latency = (
                time.perf_counter()
                - search_start_time
            )

            logger.warning(
                "Empty search query received | "
                "latency=%.4fs",
                search_latency
            )

            return {
                "question": question,
                "answer": (
                    "Search query cannot be empty."
                ),
                "sources": []
            }

        question = question.strip()

        # Make sure top_k never exceeds 5
        top_k = max(
            1,
            min(top_k, 5)
        )

        # -----------------------------------------------------
        # 2. Generate query embedding
        # -----------------------------------------------------

        embedding_start_time = time.perf_counter()

        logger.info(
            "Generating embedding for search query"
        )

        try:

            question_embedding = (
                self.embedding_service.generate_embedding(
                    question
                )
            )

        except Exception as exc:

            embedding_duration = (
                time.perf_counter()
                - embedding_start_time
            )

            logger.error(
                "Search query embedding failed | "
                "duration=%.4fs | error=%s",
                embedding_duration,
                str(exc),
                exc_info=True
            )

            raise

        embedding_duration = (
            time.perf_counter()
            - embedding_start_time
        )

        logger.info(
            "Search query embedding generated successfully | "
            "duration=%.4fs",
            embedding_duration
        )

        # -----------------------------------------------------
        # 3. Search FAISS
        #
        # Retrieve more chunks than top_k because multiple
        # chunks can belong to the same document.
        # -----------------------------------------------------

        faiss_top_k = max(
            top_k * 3,
            10
        )

        logger.info(
            "Searching FAISS | top_k=%s",
            faiss_top_k
        )

        faiss_start_time = time.perf_counter()

        try:

            search_results = self.vector_store.search(
                embedding=question_embedding,
                top_k=faiss_top_k
            )

        except Exception as exc:

            faiss_duration = (
                time.perf_counter()
                - faiss_start_time
            )

            logger.error(
                "FAISS search failed | "
                "duration=%.4fs | error=%s",
                faiss_duration,
                str(exc),
                exc_info=True
            )

            raise

        faiss_duration = (
            time.perf_counter()
            - faiss_start_time
        )

        logger.info(
            "FAISS search completed | "
            "results=%s | duration=%.4fs",
            len(search_results),
            faiss_duration
        )

        # -----------------------------------------------------
        # No search results
        # -----------------------------------------------------

        if not search_results:

            search_latency = (
                time.perf_counter()
                - search_start_time
            )

            logger.warning(
                "No relevant chunks found for query=%s | "
                "latency=%.4fs",
                question,
                search_latency
            )

            return {
                "question": question,
                "answer": (
                    "I could not find the answer "
                    "in the provided documents."
                ),
                "sources": []
            }

        # -----------------------------------------------------
        # 4. Retrieve chunks and documents
        # -----------------------------------------------------

        documents_by_id = {}

        database_start_time = time.perf_counter()

        for result in search_results:

            chunk_id = result["chunk_id"]

            score = result["score"]

            chunk = self.chunk_repository.get_by_id(
                db,
                chunk_id
            )

            if not chunk:

                logger.warning(
                    "Chunk not found | chunk_id=%s",
                    chunk_id
                )

                continue

            document = self.document_repository.get_by_id(
                db,
                chunk.document_id
            )

            if not document:

                logger.warning(
                    "Document not found | document_id=%s",
                    chunk.document_id
                )

                continue

            document_id = document.id

            # -------------------------------------------------
            # Keep only the highest-scoring chunk for each
            # document.
            # -------------------------------------------------

            if (
                document_id not in documents_by_id
                or score > documents_by_id[document_id]["score"]
            ):

                documents_by_id[document_id] = {
                    "document_id": document.id,
                    "document_title": document.title,
                    "chunk_id": chunk.id,
                    "content": chunk.content,
                    "score": score
                }

        database_duration = (
            time.perf_counter()
            - database_start_time
        )

        logger.info(
            "Document retrieval completed | "
            "documents=%s | duration=%.4fs",
            len(documents_by_id),
            database_duration
        )

        # -----------------------------------------------------
        # 5. No valid documents
        # -----------------------------------------------------

        if not documents_by_id:

            search_latency = (
                time.perf_counter()
                - search_start_time
            )

            logger.warning(
                "No valid documents found after FAISS search | "
                "latency=%.4fs",
                search_latency
            )

            return {
                "question": question,
                "answer": (
                    "I could not find the answer "
                    "in the provided documents."
                ),
                "sources": []
            }

        # -----------------------------------------------------
        # 6. Sort documents by similarity score
        # -----------------------------------------------------

        documents = sorted(
            documents_by_id.values(),
            key=lambda item: item["score"],
            reverse=True
        )

        # Return only requested number of unique documents
        documents = documents[:top_k]

        logger.info(
            "Selected top unique documents | count=%s",
            len(documents)
        )

        # -----------------------------------------------------
        # 7. Generate relevance reason
        # -----------------------------------------------------

        sources = []

        context_parts = []

        relevance_start_time = time.perf_counter()

        for document in documents:

            try:

                reason = (
                    self.llm_service.generate_relevance_reason(
                        question=question,
                        document_title=document[
                            "document_title"
                        ],
                        content=document["content"]
                    )
                )

            except Exception as error:

                logger.error(
                    "Failed to generate relevance reason | "
                    "document_id=%s | error=%s",
                    document["document_id"],
                    error,
                    exc_info=True
                )

                reason = (
                    "This document contains content "
                    "that is semantically similar to "
                    "the search query."
                )

            sources.append({
                "document_id": document["document_id"],
                "document_title": document["document_title"],
                "chunk_id": document["chunk_id"],
                "score": document["score"],
                "reason": reason
            })

            # -------------------------------------------------
            # Add selected documents to LLM context
            # -------------------------------------------------

            context_parts.append(
                f"""
Document Title: {document["document_title"]}

Document Content:
{document["content"]}
"""
            )

        relevance_duration = (
            time.perf_counter()
            - relevance_start_time
        )

        logger.info(
            "Relevance reasons generated | "
            "documents=%s | duration=%.4fs",
            len(documents),
            relevance_duration
        )

        # -----------------------------------------------------
        # 8. Build context
        # -----------------------------------------------------

        context = "\n".join(
            context_parts
        )

        logger.info(
            "RAG context built | documents=%s | "
            "context_length=%s",
            len(context_parts),
            len(context)
        )

        # -----------------------------------------------------
        # 9. Generate final answer
        # -----------------------------------------------------

        answer_start_time = time.perf_counter()

        try:

            logger.info(
                "Sending query and context to LLM"
            )

            answer = self.llm_service.generate_answer(
                question=question,
                context=context
            )

            answer_duration = (
                time.perf_counter()
                - answer_start_time
            )

            logger.info(
                "LLM answer generated successfully | "
                "duration=%.4fs",
                answer_duration
            )

        except Exception as error:

            answer_duration = (
                time.perf_counter()
                - answer_start_time
            )

            logger.error(
                "LLM answer generation failed | "
                "duration=%.4fs | error=%s",
                answer_duration,
                error,
                exc_info=True
            )

            answer = (
                "The AI answer generation service is "
                "temporarily unavailable. "
                "Relevant documents were retrieved successfully."
            )

        # -----------------------------------------------------
        # 10. Calculate total search latency
        # -----------------------------------------------------

        search_latency = (
            time.perf_counter()
            - search_start_time
        )

        logger.info(
            "Search completed | "
            "sources=%s | latency=%.4fs",
            len(sources),
            search_latency
        )

        # -----------------------------------------------------
        # 11. Return final response
        # -----------------------------------------------------

        return {
            "question": question,
            "answer": answer,
            "sources": sources
        }