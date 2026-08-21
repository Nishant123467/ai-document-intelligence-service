import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.agent_service import AgentService


logger = logging.getLogger(__name__)


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/agent",
    tags=["Agent"]
)


# =========================================================
# AGENT SERVICE
# =========================================================

agent_service = AgentService()


# =========================================================
# ASK AGENT
# =========================================================

@router.post("/ask")
def ask_agent(
    question: str,
    db: Session = Depends(get_db)
):
    """
    Ask the AI Agent a question.

    The agent decides whether it needs:
    - document_search
    - web_search
    - both

    Example:

    POST /agent/ask?question=What does my uploaded document say about diabetes?

    The agent may use document_search.

    Example:

    POST /agent/ask?question=What are the latest developments in RAG?

    The agent may use web_search.

    Example:

    POST /agent/ask?question=What does my diabetes report say and what are the latest treatments?

    The agent should use both tools.
    """

    logger.info(
        "Agent API request received | question=%s",
        question
    )

    result = agent_service.run(
        db=db,
        question=question
    )

    logger.info(
        "Agent API request completed | tools_used=%s",
        result.get("tools_used", [])
    )

    return result