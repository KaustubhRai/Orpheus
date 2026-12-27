"""Tests for choosing whether an Ollama model thinks before answering."""

import httpx
import pytest

from orpheus import cli
from orpheus.config.settings import Settings
from orpheus.providers.llm.base import LLMProviderError
from orpheus.providers.llm.ollama_provider import OllamaProvider
from orpheus.schemas.context import ContextInterviewResponse


def _settings(**values) -> Settings:
    return Settings(_env_file=None, **{"llm_provider": "ollama", "ollama_think": None, **values})


@pytest.fixture
def asked(monkeypatch) -> list[str]:
    """Simulate a terminal with a thinking-capable model where the user answers yes."""
    questions: list[str] = []
    monkeypatch.setattr(cli.sys.stdin, "isatty", lambda: True, raising=False)
    monkeypatch.setattr(OllamaProvider, "supports_thinking", lambda self: True)
    monkeypatch.setattr(cli.typer, "confirm", lambda text, default: questions.append(text) or True)
    return questions


def test_user_is_asked_when_nothing_is_configured(asked) -> None:
    original = _settings()
    assert cli._choose_thinking(original, None).ollama_think is True
    assert len(asked) == 1
    assert original.ollama_think is None, "cached settings must not be mutated"


@pytest.mark.parametrize(
    ("configured", "flag", "expected"),
    [(False, None, False), (True, None, True), (True, False, False), (None, False, False)],
)
def test_flag_then_setting_apply_without_asking(asked, configured, flag, expected) -> None:
    chosen = cli._choose_thinking(_settings(ollama_think=configured), flag)
    assert chosen.ollama_think is expected
    assert asked == []


def test_not_asked_for_openai_unsupported_models_or_scripts(asked, monkeypatch) -> None:
    assert cli._choose_thinking(_settings(llm_provider="openai"), None).ollama_think is None
    monkeypatch.setattr(OllamaProvider, "supports_thinking", lambda self: False)
    assert cli._choose_thinking(_settings(), None).ollama_think is None
    monkeypatch.setattr(OllamaProvider, "supports_thinking", lambda self: True)
    monkeypatch.setattr(cli.sys.stdin, "isatty", lambda: False, raising=False)
    assert cli._choose_thinking(_settings(), None).ollama_think is None
    assert asked == []


@pytest.mark.parametrize("think", [True, False, None])
def test_think_is_sent_only_when_chosen(monkeypatch, think) -> None:
    sent: dict = {}

    def fake_post(url, *, json, timeout):
        sent.update(json)
        raise httpx.ConnectError("stop here")

    monkeypatch.setattr(httpx, "post", fake_post)
    with pytest.raises(LLMProviderError):
        OllamaProvider(_settings(ollama_think=think)).generate_structured(
            system_prompt="s", user_prompt="u", response_model=ContextInterviewResponse
        )
    assert sent.get("think") is think
    assert ("think" in sent) is (think is not None)


@pytest.mark.parametrize(
    ("body", "expected"),
    [({"capabilities": ["completion", "thinking"]}, True), ({"capabilities": []}, False)],
)
def test_supports_thinking_reads_model_capabilities(monkeypatch, body, expected) -> None:
    def fake_post(url, *, json, timeout):
        return httpx.Response(200, json=body, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", fake_post)
    assert OllamaProvider(_settings()).supports_thinking() is expected


def test_supports_thinking_is_false_when_ollama_is_unreachable(monkeypatch) -> None:
    def refuse(*args, **kwargs):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(httpx, "post", refuse)
    assert OllamaProvider(_settings()).supports_thinking() is False
