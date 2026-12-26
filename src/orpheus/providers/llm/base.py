"""Provider-neutral interface for structured LLM responses."""

from __future__ import annotations

from typing import Protocol, TypeVar

from pydantic import BaseModel


T = TypeVar("T", bound=BaseModel)


class LLMProviderError(RuntimeError):
    """Raised when an LLM provider cannot return a valid structured response."""


class LLMProvider(Protocol):
    """Minimal capability required by Orpheus application services."""

    def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
    ) -> T:
        """Generate and validate a structured response as a Pydantic model."""
        ...
