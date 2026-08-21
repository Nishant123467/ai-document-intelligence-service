
import logging
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.services.health_service import HealthService

from app.api.documents import router as document_router
from app.api.search import router as search_router
from app.api.agent import router as agent_router

from app.core.logging_config import setup_logging
from app.core.exceptions import (
    AppException,
    DatabaseException,
)

from app.db.database import Base, engine

from app.models.document import Document
from app.models.document_chunk import DocumentChunk


# =========================================================
# LOGGING
# =========================================================

setup_logging()

logger = logging.getLogger(__name__)


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

Base.metadata.create_all(bind=engine)


# =========================================================
# FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title="AI Document Intelligence Service",
    description="Healthcare Document Intelligence API",
    version="1.0.0",
)


# =========================================================
# DATABASE EXCEPTION HANDLER
# =========================================================

@app.exception_handler(DatabaseException)
async def database_exception_handler(
    request: Request,
    exc: DatabaseException
):
    """
    Handle database-related application exceptions.

    The actual database error is logged internally,
    but sensitive database details are not returned
    to the API client.
    """

    logger.exception(
        "Database error | method=%s | path=%s | "
        "status=%s | error=%s",
        request.method,
        request.url.path,
        exc.status_code,
        exc.message
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": "Database operation failed"
        }
    )


# =========================================================
# APPLICATION EXCEPTION HANDLER
# =========================================================

@app.exception_handler(AppException)
async def app_exception_handler(
    request: Request,
    exc: AppException
):
    """
    Handle known application exceptions.

    Examples:
    - Invalid input
    - Empty document
    - Duplicate document
    - Invalid search query
    - AI service failure
    """

    logger.error(
        "Application error | method=%s | path=%s | "
        "status=%s | error=%s",
        request.method,
        request.url.path,
        exc.status_code,
        exc.message
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.message
        }
    )


# =========================================================
# GLOBAL EXCEPTION HANDLER
# =========================================================

@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    """
    Handle unexpected/unhandled exceptions.

    Internal error details are logged on the server
    but are not exposed to API clients.
    """

    logger.exception(
        "Unhandled exception | method=%s | path=%s | error=%s",
        request.method,
        request.url.path,
        str(exc)
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error"
        }
    )


# =========================================================
# ROUTERS
# =========================================================

app.include_router(document_router)
app.include_router(search_router)
app.include_router(agent_router)


# =========================================================
# SERVICES
# =========================================================

health_service = HealthService()


# =========================================================
# REQUEST LOGGING MIDDLEWARE
# =========================================================

@app.middleware("http")
async def request_logging_middleware(
    request: Request,
    call_next
):
    """
    Log every incoming request and its processing time.
    """

    start_time = time.perf_counter()

    logger.info(
        "Incoming request | method=%s | path=%s",
        request.method,
        request.url.path
    )

    try:

        response = await call_next(request)

        processing_time = (
            time.perf_counter() - start_time
        )

        logger.info(
            "Request completed | method=%s | path=%s | "
            "status=%s | processing_time=%.4fs",
            request.method,
            request.url.path,
            response.status_code,
            processing_time
        )

        return response

    except Exception as exc:

        processing_time = (
            time.perf_counter() - start_time
        )

        logger.exception(
            "Request failed | method=%s | path=%s | "
            "processing_time=%.4fs | error=%s",
            request.method,
            request.url.path,
            processing_time,
            str(exc)
        )

        raise


# =========================================================
# HEALTH ENDPOINT
# =========================================================

@app.get("/health")
def health():

    logger.info(
        "Health endpoint accessed"
    )

    return health_service.get_health()


# =========================================================
# ROOT ENDPOINT
# =========================================================

@app.get("/")
def root():

    logger.info(
        "Root endpoint accessed"
    )

    return {
        "message": "AI Document Intelligence Service is running"
    }

