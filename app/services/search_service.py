
from sqlalchemy.orm import Session

from app.repositories.document_repository import DocumentRepository
from app.repositories.document_chunk_repository import DocumentChunkRepository

from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.llm_service import LLMService


class SearchService:

    def __init__(self):

        # 1. Convert query into embedding
        self.embedding_service = EmbeddingService()

        # 2. Search chunk embeddings in FAISS
        self.vector_store = VectorStore()

        # 3. Get chunks from database
        self.chunk_repository = DocumentChunkRepository()

        # 4. Get parent documents from database
        self.repository = DocumentRepository()

        # 5. Generate final answer and relevance reasons
        self.llm_service = LLMService()

    def search(
        self,
        db: Session,
        query: str,
        top_k: int = 5
    ):

        # =====================================================
        # STEP 1: Validate query
        # =====================================================

        if not query or not query.strip():
            return {
                "answer": "Search query cannot be empty.",
                "sources": []
            }

        query = query.strip()

        # Keep top_k within a reasonable range
        top_k = max(1, min(top_k, 5))

        # =====================================================
        # STEP 2: Convert user query into embedding
        # =====================================================

        query_embedding = (
            self.embedding_service.generate_embedding(
                query
            )
        )

        # =====================================================
        # STEP 3: Search FAISS
        # =====================================================

        vector_results = self.vector_store.search(
            embedding=query_embedding,
            top_k=top_k
        )

        # =====================================================
        # STEP 4: Get chunks from database
        # =====================================================

        chunks = []

        for item in vector_results:

            chunk = self.chunk_repository.get_by_id(
                db,
                item["chunk_id"]
            )

            if chunk:

                chunks.append({
                    "chunk_id": chunk.id,
                    "document_id": chunk.document_id,
                    "content": chunk.content,
                    "score": item["score"]
                })

        # =====================================================
        # STEP 5: Handle no results
        # =====================================================

        if not chunks:

            return {
                "answer": "I could not find any relevant documents.",
                "sources": []
            }

        # =====================================================
        # STEP 6: Get parent documents
        # =====================================================

        documents = []

        for chunk in chunks:

            document = self.repository.get_by_id(
                db,
                chunk["document_id"]
            )

            if document:

                # Generate explanation for why this
                # document is relevant to the query
                reason = self.llm_service.generate_relevance_reason(
                    question=query,
                    document_title=document.title,
                    content=chunk["content"]
                )

                documents.append({
                    "document_id": document.id,
                    "title": document.title,
                    "chunk_id": chunk["chunk_id"],
                    "content": chunk["content"],
                    "score": chunk["score"],
                    "reason": reason
                })

        # =====================================================
        # STEP 7: Handle documents not found
        # =====================================================

        if not documents:

            return {
                "answer": "I could not find any relevant documents.",
                "sources": []
            }

        # =====================================================
        # STEP 8: Build context for LLM
        # =====================================================

        context_parts = []

        for document in documents:

            context_parts.append(
                f"""
Document ID: {document["document_id"]}
Title: {document["title"]}

Content:
{document["content"]}
"""
            )

        context = "\n".join(context_parts)

        # =====================================================
        # STEP 9: Generate final answer using LLM
        # =====================================================

        answer = self.llm_service.generate_answer(
            question=query,
            context=context
        )

        # =====================================================
        # STEP 10: Return final RAG response
        # =====================================================

        return {
            "answer": answer,
            "sources": [
                {
                    "document_id": document["document_id"],
                    "title": document["title"],
                    "chunk_id": document["chunk_id"],
                    "score": document["score"],
                    "reason": document["reason"]
                }
                for document in documents
            ]
        }

