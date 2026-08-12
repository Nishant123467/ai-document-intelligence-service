import time

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.database import engine
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore


class HealthService:

    def __init__(self):
        self.start_time = time.time()

    def check_database(self) -> str:
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return "healthy"

        except Exception:
            return "unhealthy"

    def check_ai_service(self) -> str:
        try:
            # We only verify that the embedding service
            # can be initialized.
            EmbeddingService()

            return "healthy"

        except Exception:
            return "unhealthy"

    def check_vector_database(self) -> str:
        try:
            vector_store = VectorStore()

            # Access FAISS index to verify it can be loaded.
            vector_store.index.ntotal

            return "healthy"

        except Exception:
            return "unhealthy"

    def get_health(self) -> dict:

        database_status = self.check_database()
        ai_status = self.check_ai_service()
        vector_status = self.check_vector_database()

        uptime = time.time() - self.start_time

        overall_status = (
            "healthy"
            if (
                database_status == "healthy"
                and ai_status == "healthy"
                and vector_status == "healthy"
            )
            else "degraded"
        )

        return {
            "status": overall_status,
            "database": database_status,
            "ai_service": ai_status,
            "vector_database": vector_status,
            "uptime_seconds": round(uptime, 2),
        }