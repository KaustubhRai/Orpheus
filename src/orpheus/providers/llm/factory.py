"""Factory for selecting the configured LLM provider."""

from __future__ import annotations

from orpheus.config.settings import Settings
from orpheus.providers.llm.base import LLMProvider
from orpheus.providers.llm.ollama_provider import OllamaProvider
from orpheus.providers.llm.openai_provider import OpenAIProvider


def create_llm_provider(settings: Settings) -> LLMProvider:
    if settings.llm_provider == "openai":
        return OpenAIProvider(settings)
    if settings.llm_provider == "ollama":
        return OllamaProvider(settings)
    raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")
