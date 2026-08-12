
from unittest.mock import MagicMock, patch

import pytest

from app.services.llm_service import (
    LLMService,
    APITimeoutError,
    APIConnectionError,
)


def create_service():
    """
    Create LLMService without requiring a real OpenAI API key.
    """
    service = LLMService.__new__(LLMService)

    service.client = MagicMock()

    service.timeout = 30.0
    service.max_retries = 3
    service.retry_delay = 0

    return service


def test_openai_call_succeeds_on_first_attempt():
    service = create_service()

    mock_response = MagicMock()
    mock_response.output_text = "Test response"

    service.client.responses.create.return_value = mock_response

    result = service._call_openai("Test prompt")

    assert result == "Test response"
    assert service.client.responses.create.call_count == 1


def test_openai_call_retries_after_timeout():
    service = create_service()

    mock_response = MagicMock()
    mock_response.output_text = "Success after retry"

    service.client.responses.create.side_effect = [
        APITimeoutError("Request timed out"),
        mock_response,
    ]

    result = service._call_openai("Test prompt")

    assert result == "Success after retry"
    assert service.client.responses.create.call_count == 2


def test_openai_call_retries_after_connection_failure():
    service = create_service()

    mock_response = MagicMock()
    mock_response.output_text = "Success after connection retry"

    service.client.responses.create.side_effect = [
        APIConnectionError(request=MagicMock()),
        mock_response,
    ]

    result = service._call_openai("Test prompt")

    assert result == "Success after connection retry"
    assert service.client.responses.create.call_count == 2


def test_openai_call_fails_after_all_retries():
    service = create_service()

    service.client.responses.create.side_effect = (
        APITimeoutError("OpenAI timeout")
    )

    with pytest.raises(APITimeoutError):
        service._call_openai("Test prompt")

    assert service.client.responses.create.call_count == 3


def test_non_retryable_error_is_not_retried():
    service = create_service()

    service.client.responses.create.side_effect = ValueError(
        "Invalid request"
    )

    with pytest.raises(ValueError, match="Invalid request"):
        service._call_openai("Test prompt")

    assert service.client.responses.create.call_count == 1


def test_generate_summary_uses_openai():
    service = create_service()

    service._call_openai = MagicMock(
        return_value="Patient has diabetes."
    )

    result = service.generate_summary(
        "Patient has diabetes."
    )

    assert result == "Patient has diabetes."

    service._call_openai.assert_called_once()


def test_generate_category_returns_valid_category():
    service = create_service()

    service._call_openai = MagicMock(
        return_value="Clinical"
    )

    result = service.generate_category(
        "Patient has diabetes."
    )

    assert result == "Clinical"


def test_generate_category_falls_back_to_other():
    service = create_service()

    service._call_openai = MagicMock(
        return_value="Invalid Category"
    )

    result = service.generate_category(
        "Patient has diabetes."
    )

    assert result == "Other"


def test_generate_category_handles_ai_failure():
    service = create_service()

    service._call_openai = MagicMock(
        side_effect=APITimeoutError("AI timeout")
    )

    with pytest.raises(APITimeoutError):
        service.generate_category(
            "Patient has diabetes."
        )


@patch("app.services.llm_service.time.sleep")
def test_retry_uses_backoff(mock_sleep):
    service = create_service()

    mock_response = MagicMock()
    mock_response.output_text = "Success"

    service.retry_delay = 2

    service.client.responses.create.side_effect = [
        APITimeoutError("Timeout 1"),
        APITimeoutError("Timeout 2"),
        mock_response,
    ]

    result = service._call_openai("Test prompt")

    assert result == "Success"
    assert service.client.responses.create.call_count == 3

    assert mock_sleep.call_count == 2

    mock_sleep.assert_any_call(2)
    mock_sleep.assert_any_call(4)

