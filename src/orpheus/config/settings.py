"""Central application settings loaded from environment variables and .env."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for Orpheus."""

    model_config = SettingsConfigDict(
        env_prefix="ORPHEUS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    llm_provider: Literal["openai", "ollama"] = "ollama"
    openai_api_key: SecretStr | None = Field(
        default=None,
        validation_alias="OPENAI_API_KEY",
    )
    openai_model: str = "gpt-4.1-mini"
    ollama_model: str = "qwen2.5:7b"
    ollama_base_url: str = "http://localhost:11434"
    # None means undecided: the CLI may ask, otherwise the model's own default applies.
    ollama_think: bool | None = None
    llm_timeout_seconds: float = Field(default=120.0, gt=0, le=600)
    max_clarification_rounds: int = Field(default=4, ge=1, le=10)
    max_questions_per_round: int = Field(default=3, ge=1, le=8)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings for the current process."""
    return Settings()


def clear_settings_cache() -> None:
    """Clear cached settings, primarily for tests and configuration reloads."""
    get_settings.cache_clear()
