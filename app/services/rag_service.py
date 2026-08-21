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

        # =====================================================
        # SERVICES
        # =====================================================

        self.embedding_service = EmbeddingService()

        self.vector_store = VectorStore()

        self.chunk_repository = DocumentChunkRepository()

        self.document_repository = DocumentRepository()

        # Keep LLMService because ask_question()
        # is still used by the existing document search API.
        #
        # IMPORTANT:
        # AgentService will NOT use this LLM directly.
        #
        self.llm_service = LLMService()

        logger.info(
            "RAGService initialized"
        )

    # =========================================================
    # RETRIEVE DOCUMENTS
    # =========================================================
    #
    # This method is used by the Agent.
    #
    # IMPORTANT:
    #
    # This method ONLY performs retrieval.
    #
    # It does NOT generate an answer.
    #
    # Flow:
    #
    # Question
    #     ↓
    # Generate embedding
    #     ↓
    # FAISS vector search
    #     ↓
    # Retrieve chunks
    #     ↓
    # Retrieve documents
    #     ↓
    # Select top unique documents
    #     ↓
    # Return evidence
    #
    # AgentService will then use this evidence to generate
    # the final answer.
    #
    # =========================================================

    def retrieve_documents(
        self,
        db: Session,
        question: str,
        top_k: int = 5
    ) -> dict:

        search_start_time = time.perf_counter()

        logger.info(
            "Document retrieval started | "
            "question=%s | top_k=%s",
            question,
            top_k
        )

        # =====================================================
        # 1. VALIDATE QUESTION
        # =====================================================

        if not question or not question.strip():

            logger.warning(
                "Empty document search query received"
            )

            return {
                "question": question,
                "documents": [],
                "sources": [],
                "search_latency": 0
            }

        question = question.strip()

        # Never allow more than 5 documents.
        top_k = max(
            1,
            min(top_k, 5)
        )

        # =====================================================
        # 2. GENERATE QUERY EMBEDDING
        # =====================================================

        embedding_start_time = time.perf_counter()

        logger.info(
            "Generating embedding for document search"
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
                "Document search embedding failed | "
                "duration=%.4fs | error=%s",
                embedding_duration,
                exc,
                exc_info=True
            )

            raise

        embedding_duration = (
            time.perf_counter()
            - embedding_start_time
        )

        logger.info(
            "Query embedding generated successfully | "
            "duration=%.4fs",
            embedding_duration
        )

        # =====================================================
        # 3. SEARCH FAISS
        # =====================================================
        #
        # Search for more chunks than the requested number
        # of documents.
        #
        # Example:
        #
        # top_k = 5
        # FAISS search = 15 chunks
        #
        # Why?
        #
        # Multiple chunks can belong to the same document.
        #
        # We retrieve more chunks and later select the best
        # 5 UNIQUE documents.
        #
        # =====================================================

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
                "FAISS document search failed | "
                "duration=%.4fs | error=%s",
                faiss_duration,
                exc,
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

        # =====================================================
        # 4. NO SEARCH RESULTS
        # =====================================================

        if not search_results:

            search_latency = (
                time.perf_counter()
                - search_start_time
            )

            logger.warning(
                "No relevant document chunks found | "
                "query=%s | latency=%.4fs",
                question,
                search_latency
            )

            return {
                "question": question,
                "documents": [],
                "sources": [],
                "search_latency": round(
                    search_latency,
                    4
                )
            }

        # =====================================================
        # 5. RETRIEVE CHUNKS AND DOCUMENTS
        # =====================================================

        documents_by_id = {}

        database_start_time = time.perf_counter()

        for result in search_results:

            chunk_id = result["chunk_id"]

            score = result["score"]

            # -------------------------------------------------
            # Retrieve chunk
            # -------------------------------------------------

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

            # -------------------------------------------------
            # Retrieve document
            # -------------------------------------------------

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
            # Keep highest-scoring chunk for each document
            # -------------------------------------------------

            if (
                document_id not in documents_by_id
                or score >
                documents_by_id[document_id]["score"]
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
            "Document database retrieval completed | "
            "documents=%s | duration=%.4fs",
            len(documents_by_id),
            database_duration
        )

        # =====================================================
        # 6. NO VALID DOCUMENTS
        # =====================================================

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
                "documents": [],
                "sources": [],
                "search_latency": round(
                    search_latency,
                    4
                )
            }

        # =====================================================
        # 7. SORT BY SIMILARITY SCORE
        # =====================================================

        documents = sorted(
            documents_by_id.values(),
            key=lambda item: item["score"],
            reverse=True
        )

        # Keep only requested number of unique documents.

        documents = documents[:top_k]

        logger.info(
            "Selected top unique documents | count=%s",
            len(documents)
        )

        # =====================================================
        # 8. BUILD SOURCES
        # =====================================================
        #
        # IMPORTANT:
        #
        # We DON'T call an LLM here.
        #
        # Previously:
        #
        # generate_relevance_reason()
        #
        # was called for every document.
        #
        # That caused extra LLM calls.
        #
        # Now the Agent itself can explain why a document
        # is relevant when generating the final response.
        #
        # =====================================================

        sources = []

        for document in documents:

            sources.append({

                "source_type": "document",

                "document_id": document[
                    "document_id"
                ],

                "document_title": document[
                    "document_title"
                ],

                "chunk_id": document[
                    "chunk_id"
                ],

                "score": document[
                    "score"
                ]

            })

        # =====================================================
        # 9. BUILD EVIDENCE
        # =====================================================
        #
        # This is the important data that goes back to
        # DocumentSearchTool → AgentService.
        #
        # The Agent will use:
        #
        # document title
        # document content
        # similarity score
        #
        # to generate the final response.
        #
        # =====================================================

        evidence = []

        for document in documents:

            evidence.append({

                "document_id": document[
                    "document_id"
                ],

                "document_title": document[
                    "document_title"
                ],

                "chunk_id": document[
                    "chunk_id"
                ],

                "content": document[
                    "content"
                ],

                "score": document[
                    "score"
                ]

            })

        # =====================================================
        # 10. CALCULATE SEARCH LATENCY
        # =====================================================

        search_latency = (
            time.perf_counter()
            - search_start_time
        )

        logger.info(
            "Document retrieval completed | "
            "documents=%s | latency=%.4fs",
            len(evidence),
            search_latency
        )

        # =====================================================
        # 11. RETURN RETRIEVAL RESULT
        # =====================================================

        return {

            "question": question,

            "documents": evidence,

            "sources": sources,

            "search_latency": round(
                search_latency,
                4
            )
        }

    # =========================================================
    # ASK QUESTION
    # =========================================================
    #
    # This method is kept for backward compatibility.
    #
    # Your existing document-search API may already call:
    #
    # RAGService.ask_question()
    #
    # Therefore we should NOT remove it.
    #
    # Existing API flow:
    #
    # Question
    #     ↓
    # retrieve_documents()
    #     ↓
    # Build context
    #     ↓
    # LLMService
    #     ↓
    # Answer
    #
    # IMPORTANT:
    #
    # AgentService does NOT use this method.
    #
    # AgentService uses:
    #
    # retrieve_documents()
    #
    # =========================================================

    def ask_question(
        self,
        db: Session,
        question: str,
        top_k: int = 5
    ) -> dict:

        logger.info(
            "RAG ask_question started | question=%s",
            question
        )

        # =====================================================
        # 1. RETRIEVE DOCUMENTS
        # =====================================================

        retrieval_result = self.retrieve_documents(
            db=db,
            question=question,
            top_k=top_k
        )

        documents = retrieval_result.get(
            "documents",
            []
        )

        sources = retrieval_result.get(
            "sources",
            []
        )

        # =====================================================
        # 2. NO DOCUMENTS FOUND
        # =====================================================

        if not documents:

            return {

                "question": question,

                "answer": (
                    "I could not find the answer "
                    "in the provided documents."
                ),

                "sources": sources
            }

        # =====================================================
        # 3. BUILD LLM CONTEXT
        # =====================================================

        context_parts = []

        for document in documents:

            context_parts.append(

                f"""
Document Title: {document["document_title"]}

Document Content:
{document["content"]}
"""
            )

        context = "\n".join(
            context_parts
        )

        logger.info(
            "RAG context built | "
            "documents=%s | context_length=%s",
            len(documents),
            len(context)
        )

        # =====================================================
        # 4. GENERATE ANSWER
        # =====================================================

        answer_start_time = time.perf_counter()

        try:

            answer = self.llm_service.generate_answer(
                question=question,
                context=context
            )

            answer_duration = (
                time.perf_counter()
                - answer_start_time
            )

            logger.info(
                "RAG LLM answer generated | "
                "duration=%.4fs",
                answer_duration
            )

        except Exception as error:

            logger.error(
                "RAG LLM answer generation failed | "
                "error=%s",
                error,
                exc_info=True
            )

            answer = (
                "The AI answer generation service is "
                "temporarily unavailable. "
                "Relevant documents were retrieved successfully."
            )

        # =====================================================
        # 5. RETURN RESPONSE
        # =====================================================

        return {

            "question": question,

            "answer": answer,

            "sources": sources,

            "documents": documents
        }