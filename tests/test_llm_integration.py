"""Unit tests for the FR-06 OpenAI integration."""

import traceback
from types import SimpleNamespace

import pytest
from pydantic import BaseModel

from src.llm_integration import (
    InvalidLLMResponseError,
    LLMIntegrationError,
    MissingCredentialsError,
    ModelSettings,
    generate_structured,
    generate_text,
    load_model_settings,
)


SETTINGS = ModelSettings(
    model="gpt-4o-mini",
    temperature=0.3,
    output_token_limit=1500,
)


class FakeCompletions:
    """Capture requests and return a configured response or error."""

    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.arguments = None

    def create(self, **kwargs):
        self.arguments = kwargs
        if self.error:
            raise self.error
        return self.response

    def parse(self, **kwargs):
        self.arguments = kwargs
        if self.error:
            raise self.error
        return self.response


class FakeClient:
    """Minimal client shape used by the wrapper tests."""

    def __init__(self, response=None, error=None):
        self.chat = SimpleNamespace(
            completions=FakeCompletions(response=response, error=error)
        )


class StructuredPayload(BaseModel):
    title: str
    tags: list[str]


def response_with_text(text: str):
    """Build the response shape returned by Chat Completions."""
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=text))]
    )


def structured_response(
    parsed=None,
    *,
    refusal: str | None = None,
    finish_reason: str = "stop",
):
    """Build a parsed Chat Completions response for structured-output tests."""
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason=finish_reason,
                message=SimpleNamespace(parsed=parsed, refusal=refusal),
            )
        ]
    )


def test_generate_text_returns_non_empty_text_and_uses_configured_parameters():
    client = FakeClient(response=response_with_text("Generated text"))

    result = generate_text(
        "You are a psychology content assistant.",
        "Explain the selected parenting myth.",
        client=client,
        settings=SETTINGS,
    )

    assert result == "Generated text"
    arguments = client.chat.completions.arguments
    assert arguments["model"] == "gpt-4o-mini"
    assert arguments["temperature"] == 0.3
    assert arguments["max_completion_tokens"] == 1500
    assert arguments["messages"] == [
        {
            "role": "system",
            "content": "You are a psychology content assistant.",
        },
        {"role": "user", "content": "Explain the selected parenting myth."},
    ]


def test_generate_structured_returns_typed_response_and_uses_shared_settings():
    expected = StructuredPayload(title="A structured result", tags=["one", "two"])
    client = FakeClient(response=structured_response(expected))

    result = generate_structured(
        "Return the requested structure.",
        "Generate a small structured result.",
        StructuredPayload,
        client=client,
        settings=SETTINGS,
    )

    assert result == expected
    assert isinstance(result, StructuredPayload)
    assert client.chat.completions.arguments["response_format"] is StructuredPayload
    assert client.chat.completions.arguments["model"] == "gpt-4o-mini"
    assert client.chat.completions.arguments["temperature"] == 0.3
    assert client.chat.completions.arguments["max_completion_tokens"] == 1500


def test_generate_structured_rejects_refusal():
    client = FakeClient(response=structured_response(refusal="Not permitted."))

    with pytest.raises(InvalidLLMResponseError, match="refused"):
        generate_structured(
            "System",
            "User",
            StructuredPayload,
            client=client,
            settings=SETTINGS,
        )


def test_generate_structured_rejects_incomplete_response():
    payload = StructuredPayload(title="Partial", tags=[])
    client = FakeClient(
        response=structured_response(payload, finish_reason="length")
    )

    with pytest.raises(InvalidLLMResponseError, match="token limit"):
        generate_structured(
            "System",
            "User",
            StructuredPayload,
            client=client,
            settings=SETTINGS,
        )


def test_generate_structured_rejects_missing_or_wrong_parsed_payload():
    for parsed in (None, {"title": "Not parsed", "tags": []}):
        client = FakeClient(response=structured_response(parsed))
        with pytest.raises(InvalidLLMResponseError, match="no parsed response"):
            generate_structured(
                "System",
                "User",
                StructuredPayload,
                client=client,
                settings=SETTINGS,
            )


def test_generate_structured_suppresses_provider_exception_details():
    secret = "fake-provider-secret"
    client = FakeClient(error=RuntimeError(secret))

    with pytest.raises(LLMIntegrationError) as error:
        generate_structured(
            "System",
            "User",
            StructuredPayload,
            client=client,
            settings=SETTINGS,
        )

    formatted_traceback = "".join(
        traceback.format_exception(error.type, error.value, error.tb)
    )
    assert secret not in formatted_traceback


def test_openai_model_environment_override(monkeypatch):
    monkeypatch.setenv("OPENAI_MODEL", "custom-model")
    client = FakeClient(response=response_with_text("Generated text"))

    generate_text("System", "User", client=client, settings=SETTINGS)

    assert client.chat.completions.arguments["model"] == "custom-model"


def test_missing_credentials_raise_clear_error(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(MissingCredentialsError, match="OPENAI_API_KEY"):
        generate_text("System", "User", settings=SETTINGS)


def test_api_failures_suppress_provider_exception_from_traceback():
    secret = "fake-provider-secret"
    client = FakeClient(error=RuntimeError(secret))

    with pytest.raises(LLMIntegrationError) as error:
        generate_text("System", "User", client=client, settings=SETTINGS)

    formatted_traceback = "".join(
        traceback.format_exception(error.type, error.value, error.tb)
    )

    assert str(error.value) == (
        "OpenAI request failed. Check credentials, network access, "
        "and service availability."
    )
    assert secret not in formatted_traceback


@pytest.mark.parametrize("content", ["", "   ", None])
def test_empty_response_is_rejected(content):
    client = FakeClient(response=response_with_text(content))

    with pytest.raises(InvalidLLMResponseError, match="empty response"):
        generate_text("System", "User", client=client, settings=SETTINGS)


def test_malformed_response_is_rejected():
    client = FakeClient(response=SimpleNamespace(choices=[]))

    with pytest.raises(InvalidLLMResponseError, match="malformed response"):
        generate_text("System", "User", client=client, settings=SETTINGS)


def test_invalid_messages_are_rejected_before_api_call():
    client = FakeClient(response=response_with_text("unused"))

    with pytest.raises(ValueError, match="system_message"):
        generate_text(" ", "User", client=client, settings=SETTINGS)
    assert client.chat.completions.arguments is None


def test_load_model_settings_reads_shared_configuration():
    settings = load_model_settings()

    assert settings == SETTINGS
