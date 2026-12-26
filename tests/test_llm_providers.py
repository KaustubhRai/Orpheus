"""Contract tests for the OpenAI and Ollama provider adapters."""

import sys
from types import SimpleNamespace

import httpx
import pytest
from pydantic import SecretStr

from orpheus.config.settings import Settings
from orpheus.providers.llm.base import LLMProviderError
from orpheus.providers.llm.ollama_provider import OllamaProvider
from orpheus.providers.llm.openai_provider import OpenAIProvider
from orpheus.schemas.context import (
    ApplicationContextData,
    ApplicationProfile,
    ContextInterviewResponse,
)


def _response() -> ContextInterviewResponse:
    return ContextInterviewResponse(
        summary="Context summary",
        ready_for_review=True,
        clarifying_questions=[],
        context=ApplicationContextData(
            application=ApplicationProfile(
                name="Demo",
                summary="Demo application",
                application_type="web application",
                deployment_model="unknown",
            )
        ),
    )


def test_ollama_provider_sends_json_schema_and_validates_response(monkeypatch) -> None:
    expected = _response()
    captured: dict = {}

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {"message": {"content": expected.model_dump_json()}}

    def fake_post(url, *, json, timeout):
        captured.update({"url": url, "payload": json, "timeout": timeout})
        return FakeResponse()

    monkeypatch.setattr(httpx, "post", fake_post)
    settings = Settings(_env_file=None, ollama_model="test-model")
    result = OllamaProvider(settings).generate_structured(
        system_prompt="system",
        user_prompt="user",
        response_model=ContextInterviewResponse,
    )

    assert result == expected
    assert captured["url"] == "http://localhost:11434/api/chat"
    assert captured["payload"]["model"] == "test-model"
    assert captured["payload"]["stream"] is False
    assert captured["payload"]["format"] == ContextInterviewResponse.model_json_schema()


def test_ollama_provider_reports_connection_failure(monkeypatch) -> None:
    def fail_post(*args, **kwargs):
        raise httpx.ConnectError("connection refused")

    monkeypatch.setattr(httpx, "post", fail_post)
    provider = OllamaProvider(Settings(_env_file=None))

    with pytest.raises(LLMProviderError, match="Could not reach Ollama"):
        provider.generate_structured(
            system_prompt="system",
            user_prompt="user",
            response_model=ContextInterviewResponse,
        )


def test_openai_provider_uses_sdk_structured_parse(monkeypatch) -> None:
    expected = _response()
    captured: dict = {}

    class FakeCompletions:
        def parse(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(refusal=None, parsed=expected)
                    )
                ]
            )

    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions()))

    class FakeOpenAI:
        def __init__(self, **kwargs):
            captured["client_config"] = kwargs
            self.chat = fake_client.chat

    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(OpenAI=FakeOpenAI))
    settings = Settings(
        _env_file=None,
        openai_api_key=SecretStr("fake-key"),
        openai_model="test-model",
    )
    provider = OpenAIProvider(settings)
    result = provider.generate_structured(
        system_prompt="system",
        user_prompt="user",
        response_model=ContextInterviewResponse,
    )

    assert result == expected
    assert captured["model"] == "test-model"
    assert captured["response_format"] is ContextInterviewResponse
    assert captured["client_config"]["api_key"] == "fake-key"


def test_openai_provider_requires_api_key() -> None:
    with pytest.raises(LLMProviderError, match="OPENAI_API_KEY is not configured"):
        OpenAIProvider(Settings(_env_file=None, openai_api_key=None))
