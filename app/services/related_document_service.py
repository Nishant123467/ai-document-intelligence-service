from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.document_repository import DocumentRepository
from app.repositories.document_chunk_repository import DocumentChunkRepository

from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.llm_service import LLMService


class RelatedDocumentService:

    def __init__(self):

        self.embedding_service = EmbeddingService()

        self.vector_store = VectorStore()

        self.document_repository = DocumentRepository()

        self.chunk_repository = DocumentChunkRepository()

        self.llm_service = LLMService()

    def get_related_documents(
        self,
        db: Session,
        document_id: int,
        top_k: int = 5
    ):

        # 1. Get requested document
        document = self.document_repository.get_by_id(
            db,
            document_id
        )

        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        # 2. Get document chunks
        chunks = self.chunk_repository.get_by_document_id(
            db,
            document_id
        )

        if not chunks:
            return {
                "document_id": document_id,
                "related_documents": []
            }

        # 3. Generate embeddings for the document chunks
        results = []

        for chunk in chunks:

            embedding = self.embedding_service.generate_embedding(
                chunk.content
            )

            vector_results = self.vector_store.search(
                embedding=embedding,
                top_k=top_k + 10
            )

            for item in vector_results:

                related_chunk_id = item["chunk_id"]

                # Do not recommend the same chunk
                if related_chunk_id == chunk.id:
                    continue

                related_chunk = (
                    self.chunk_repository.get_by_id(
                        db,
                        related_chunk_id
                    )
                )

                if not related_chunk:
                    continue

                # Do not recommend chunks belonging
                # to the same document
                if related_chunk.document_id == document_id:
                    continue

                related_document = (
                    self.document_repository.get_by_id(
                        db,
                        related_chunk.document_id
                    )
                )

                if not related_document:
                    continue

                results.append({
                    "document_id": related_document.id,
                    "title": related_document.title,
                    "chunk_id": related_chunk.id,
                    "content": related_chunk.content,
                    "score": item["score"]
                })

        # 4. No related documents
        if not results:
            return {
                "document_id": document_id,
                "related_documents": []
            }

        # 5. Keep highest score for each document
        document_results = {}

        for result in results:

            existing = document_results.get(
                result["document_id"]
            )

            if (
                existing is None
                or result["score"] > existing["score"]
            ):
                document_results[
                    result["document_id"]
                ] = result

        # 6. Sort by similarity score
        related_documents = sorted(
            document_results.values(),
            key=lambda x: x["score"],
            reverse=True
        )

        # 7. Limit results
        related_documents = related_documents[:top_k]

        # 8. Generate recommendation reason
        final_results = []

        for result in related_documents:

            reason = self.llm_service.generate_relevance_reason(
                question=f"Find documents similar to '{document.title}'",
                document_title=result["title"],
                content=result["content"]
            )

            final_results.append({
                "document_id": result["document_id"],
                "title": result["title"],
                "score": result["score"],
                "reason": reason
            })

        return {
            "document_id": document_id,
            "related_documents": final_results
        }