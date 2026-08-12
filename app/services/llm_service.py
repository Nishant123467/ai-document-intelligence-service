import logging
import os
import time

from dotenv import load_dotenv
from openai import (
    OpenAI,
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
    InternalServerError,
)

from app.core.exceptions import AIServiceException


# =========================================================
# ENVIRONMENT
# =========================================================

load_dotenv()


# =========================================================
# LOGGER
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# LLM SERVICE
# =========================================================

class LLMService:

    def __init__(self):

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:

            raise AIServiceException(
                "OPENAI_API_KEY is not configured"
            )

        # OpenAI request timeout
        self.timeout = 30.0

        self.client = OpenAI(
            api_key=api_key,
            timeout=self.timeout
        )

        # Retry configuration
        self.max_retries = 3

        # Initial retry delay
        #
        # Attempt 1 -> 2 seconds
        # Attempt 2 -> 4 seconds
        self.retry_delay = 2


    # =====================================================
    # INTERNAL OPENAI CALL
    # =====================================================

    def _call_openai(
        self,
        prompt: str
    ) -> str:

        last_error = None

        for attempt in range(
            1,
            self.max_retries + 1
        ):

            try:

                response = self.client.responses.create(
                    model="gpt-5-mini",
                    input=prompt
                )

                result = response.output_text.strip()

                if not result:

                    raise AIServiceException(
                        "AI service returned an empty response"
                    )

                return result


            # -------------------------------------------------
            # TIMEOUT
            # -------------------------------------------------

            except APITimeoutError as error:

                last_error = error

                logger.warning(
                    "OpenAI timeout "
                    "(attempt %s/%s)",
                    attempt,
                    self.max_retries
                )

                if attempt < self.max_retries:

                    delay = (
                        self.retry_delay
                        * (2 ** (attempt - 1))
                    )

                    logger.info(
                        "Retrying OpenAI request in %s seconds",
                        delay
                    )

                    time.sleep(delay)


            # -------------------------------------------------
            # CONNECTION FAILURE
            # -------------------------------------------------

            except APIConnectionError as error:

                last_error = error

                logger.warning(
                    "OpenAI connection failure "
                    "(attempt %s/%s): %s",
                    attempt,
                    self.max_retries,
                    error
                )

                if attempt < self.max_retries:

                    delay = (
                        self.retry_delay
                        * (2 ** (attempt - 1))
                    )

                    logger.info(
                        "Retrying OpenAI request in %s seconds",
                        delay
                    )

                    time.sleep(delay)


            # -------------------------------------------------
            # RATE LIMIT
            # -------------------------------------------------

            except RateLimitError as error:

                last_error = error

                logger.warning(
                    "OpenAI rate limit "
                    "(attempt %s/%s)",
                    attempt,
                    self.max_retries
                )

                if attempt < self.max_retries:

                    delay = (
                        self.retry_delay
                        * (2 ** (attempt - 1))
                    )

                    logger.info(
                        "Retrying OpenAI request in %s seconds",
                        delay
                    )

                    time.sleep(delay)


            # -------------------------------------------------
            # OPENAI SERVER ERROR
            # -------------------------------------------------

            except InternalServerError as error:

                last_error = error

                logger.warning(
                    "OpenAI internal server error "
                    "(attempt %s/%s)",
                    attempt,
                    self.max_retries
                )

                if attempt < self.max_retries:

                    delay = (
                        self.retry_delay
                        * (2 ** (attempt - 1))
                    )

                    logger.info(
                        "Retrying OpenAI request in %s seconds",
                        delay
                    )

                    time.sleep(delay)


            # -------------------------------------------------
            # OUR APPLICATION EXCEPTIONS
            # -------------------------------------------------

            except AIServiceException:

                raise


            # -------------------------------------------------
            # OTHER UNEXPECTED ERRORS
            # -------------------------------------------------

            except Exception as error:

                logger.exception(
                    "Unexpected OpenAI error: %s",
                    error
                )

                raise AIServiceException(
                    "AI service encountered an unexpected error"
                ) from error


        # =====================================================
        # ALL RETRIES FAILED
        # =====================================================

        if isinstance(
            last_error,
            APITimeoutError
        ):

            raise AIServiceException(
                "AI service request timed out after multiple attempts"
            ) from last_error


        if isinstance(
            last_error,
            RateLimitError
        ):

            raise AIServiceException(
                "AI service rate limit exceeded after multiple attempts"
            ) from last_error


        if isinstance(
            last_error,
            APIConnectionError
        ):

            raise AIServiceException(
                "Unable to connect to AI service after multiple attempts"
            ) from last_error


        if isinstance(
            last_error,
            InternalServerError
        ):

            raise AIServiceException(
                "AI service is temporarily unavailable"
            ) from last_error


        raise AIServiceException(
            "AI service request failed"
        )


    # =====================================================
    # GENERATE FINAL RAG ANSWER
    # =====================================================

    def generate_answer(
        self,
        question: str,
        context: str
    ) -> str:

        prompt = f"""
You are a document question-answering assistant.

Your job is to answer the user's question using ONLY
the information provided in the document context.

Rules:

1. Use only the provided context.
2. Do not use outside knowledge.
3. Do not invent or assume information.
4. Give a clear and concise answer.
5. When the question asks which document contains
   the answer, mention the document title and explain
   why it is relevant.
6. Use the actual content of the documents in your answer.
7. If the answer cannot be found in the context, say:
   "I could not find the answer in the provided documents."

## Document Context:

{context}

User Question:
{question}

Answer:
"""

        return self._call_openai(prompt)


    # =====================================================
    # GENERATE RELEVANCE REASON
    # =====================================================

    def generate_relevance_reason(
        self,
        question: str,
        document_title: str,
        content: str
    ) -> str:

        prompt = f"""
You are a document relevance assistant.

Determine why the document is relevant to the user's question.

Use ONLY the document content.

User Question:
{question}

Document Title:
{document_title}

Document Content:
{content}

Give one short sentence explaining why this document is relevant.

Do not invent information.
"""

        return self._call_openai(prompt)


    # =====================================================
    # GENERATE DOCUMENT SUMMARY
    # =====================================================

    def generate_summary(
        self,
        content: str
    ) -> str:

        prompt = f"""
You are a medical document summarization assistant.

Summarize the provided document using ONLY the information
contained in the document.

Rules:

1. Do not use outside knowledge.
2. Do not invent information.
3. Keep the summary concise.
4. Include the important medical information.
5. Return only the summary.

Document:
{content}

Summary:
"""

        return self._call_openai(prompt)


    # =====================================================
    # GENERATE DOCUMENT CATEGORY
    # =====================================================

    def generate_category(
        self,
        content: str
    ) -> str:

        prompt = f"""
You are a document classification assistant.

Classify the document into ONE of these categories:

- Clinical
- Lab Report
- Prescription
- Medical
- Other

Use ONLY the document content.

Return ONLY the category name.
Do not provide an explanation.

Document:
{content}

Category:
"""

        category = self._call_openai(prompt)

        allowed_categories = {
            "Clinical",
            "Lab Report",
            "Prescription",
            "Medical",
            "Other"
        }

        if category not in allowed_categories:

            return "Other"

        return category