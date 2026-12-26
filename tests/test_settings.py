"""Tests for Orpheus runtime settings."""

from pydantic import SecretStr

from orpheus.config.settings import Settings


def test_settings_default_to_ollama() -> None:
    settings = Settings(_env_file=None)
    assert settings.llm_provider == "ollama"
    assert settings.ollama_model == "qwen2.5:7b"


def test_settings_can_select_openai_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("ORPHEUS_LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    settings = Settings(_env_file=None)

    assert settings.llm_provider == "openai"
    assert isinstance(settings.openai_api_key, SecretStr)
    assert settings.openai_api_key.get_secret_value() == "test-key"
