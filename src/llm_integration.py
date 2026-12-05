"""OpenAI Chat Completions integration for the content-generation pipeline."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeVar

from openai import (
    ContentFilterFinishReasonError,
    LengthFinishReasonError,
    OpenAI,
)
from pydantic import BaseModel


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_SETTINGS_PATH = PROJECT_ROOT / "config" / "model_settings.json"
DEFAULT_TIMEOUT_SECONDS = 30.0
ResponseModel = TypeVar("ResponseModel", bound=BaseModel)


class LLMIntegrationError(RuntimeError):
    """Raised when an LLM request or response cannot be used safely."""


class MissingCredentialsError(LLMIntegrationError):
    """Raised when the OpenAI API key is not configured."""


class InvalidLLMResponseError(LLMIntegrationError):
    """Raised when OpenAI returns no usable text content."""


@dataclass(frozen=True)
class ModelSettings:
    """Validated model settings used for one Chat Completions request."""

    model: str
    temperature: float
    output_token_limit: int


def load_model_settings(
    settings_path: str | Path = MODEL_SETTINGS_PATH,
) -> ModelSettings:
    """Load and validate the shared model configuration."""
    path = Path(settings_path)
    try:
        raw_settings = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise LLMIntegrationError(
            f"Could not load model settings from {path}."
        ) from error

    model = raw_settings.get("model")
    temperature = raw_settings.get("temperature")
    output_token_limit = raw_settings.get("output_token_limit")
    if (
        not isinstance(model, str)
        or not model.strip()
        or not isinstance(temperature, (int, float))
        or not 0 <= temperature <= 2
        or not isinstance(output_token_limit, int)
        or output_token_limit <= 0
    ):
        raise LLMIntegrationError(
            f"Invalid model settings in {path}."
        )

    return ModelSettings(
        model=model.strip(),
        temperature=float(temperature),
        output_token_limit=output_token_limit,
    )


def _get_api_key() -> str:
    """Return the configured API key without exposing it in errors."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise MissingCredentialsError(
            "OPENAI_API_KEY is not configured."
        )
    return api_key


def _validate_message(name: str, message: str) -> None:
    """Reject empty message content before making an API request."""
    if not isinstance(message, str) or not message.strip():
        raise ValueError(f"{name} must be a non-empty string.")


def _extract_text(response: Any) -> str:
    """Extract non-empty assistant text from a Chat Completions response."""
    try:
        content = response.choices[0].message.content
    except (AttributeError, IndexError, KeyError, TypeError) as error:
        raise InvalidLLMResponseError(
            "OpenAI returned a malformed response."
        ) from error

    if not isinstance(content, str) or not content.strip():
        raise InvalidLLMResponseError(
            "OpenAI returned an empty response."
        )
    return content.strip()


def generate_text(
    system_message: str,
    user_message: str,
    *,
    client: Any | None = None,
    settings: ModelSettings | None = None,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
) -> str:
    """Generate text with OpenAI Chat Completions.

    ``client`` is injectable so unit tests can mock the external API without
    requiring credentials or making network requests.
    """
    _validate_message("system_message", system_message)
    _validate_message("user_message", user_message)
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be greater than zero.")

    request_settings = settings or load_model_settings()
    request_client = client or OpenAI(
        api_key=_get_api_key(),
        timeout=timeout_seconds,
        max_retries=0,
    )

    try:
        response = request_client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", request_settings.model),
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message},
            ],
            temperature=request_settings.temperature,
            max_completion_tokens=request_settings.output_token_limit,
            timeout=timeout_seconds,
        )
    except Exception:
        raise LLMIntegrationError(
            "OpenAI request failed. Check credentials, network access, "
            "and service availability."
        ) from None

    return _extract_text(response)


def generate_structured(
    system_message: str,
    user_message: str,
    response_model: type[ResponseModel],
    *,
    client: Any | None = None,
    settings: ModelSettings | None = None,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
) -> ResponseModel:
    """Generate a response constrained to a Pydantic model's JSON schema."""
    _validate_message("system_message", system_message)
    _validate_message("user_message", user_message)
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be greater than zero.")
    if not isinstance(response_model, type) or not issubclass(response_model, BaseModel):
        raise TypeError("response_model must be a Pydantic BaseModel class.")

    request_settings = settings or load_model_settings()
    request_client = client or OpenAI(
        api_key=_get_api_key(),
        timeout=timeout_seconds,
        max_retries=0,
    )

    try:
        response = request_client.chat.completions.parse(
            model=os.getenv("OPENAI_MODEL", request_settings.model),
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message},
            ],
            response_format=response_model,
            temperature=request_settings.temperature,
            max_completion_tokens=request_settings.output_token_limit,
            timeout=timeout_seconds,
        )
    except LengthFinishReasonError:
        raise InvalidLLMResponseError(
            "OpenAI's structured response was incomplete because it reached the token limit."
        ) from None
    except ContentFilterFinishReasonError:
        raise InvalidLLMResponseError(
            "OpenAI's structured response was interrupted by a content filter."
        ) from None
    except Exception:
        raise LLMIntegrationError(
            "OpenAI structured request failed. Check credentials, network access, "
            "model access, and service availability."
        ) from None

    try:
        choice = response.choices[0]
        message = choice.message
        if message.refusal:
            raise InvalidLLMResponseError(
                "OpenAI refused to generate the requested structured response."
            )
        if choice.finish_reason == "length":
            raise InvalidLLMResponseError(
                "OpenAI's structured response was incomplete because it reached the token limit."
            )
        if choice.finish_reason == "content_filter":
            raise InvalidLLMResponseError(
                "OpenAI's structured response was interrupted by a content filter."
            )
        parsed = message.parsed
    except InvalidLLMResponseError:
        raise
    except (AttributeError, IndexError, KeyError, TypeError) as error:
        raise InvalidLLMResponseError(
            "OpenAI returned a malformed structured response."
        ) from error

    if not isinstance(parsed, response_model):
        raise InvalidLLMResponseError(
            "OpenAI returned no parsed response matching the requested schema."
        )
    return parsed
