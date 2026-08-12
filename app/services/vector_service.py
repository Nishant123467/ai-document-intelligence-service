from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore


class VectorService:

    def __init__(self):

        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()

    # =========================================================
    # ADD CHUNK
    # =========================================================

    def add_chunk(
        self,
        chunk_id: int,
        text: str
    ) -> None:

        # 1. Generate embedding for chunk
        embedding = (
            self.embedding_service.generate_embedding(
                text
            )
        )

        # 2. Store embedding in FAISS
        #    FAISS maps vector position → chunk_id
        self.vector_store.add(
            embedding,
            chunk_id
        )

    # =========================================================
    # DELETE CHUNK
    # =========================================================

    def delete_chunk(
        self,
        chunk_id: int
    ) -> None:

        # Delete chunk embedding from FAISS
        self.vector_store.delete(
            chunk_id
        )