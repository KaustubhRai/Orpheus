"""OpenAI implementation of the structured LLM provider interface."""

from __future__ import annotations

import logging
import time
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from orpheus.config.settings import Settings
from orpheus.providers.llm.base import LLMProviderError

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class OpenAIProvider:
    def __init__(self, settings: Settings) -> None:
        if settings.openai_api_key is None or not settings.openai_api_key.get_secret_value():
            raise LLMProviderError(
                "OPENAI_API_KEY is not configured. Add it to your environment or .env file."
            )

        try:
            from openai import OpenAI
        except ImportError as exc:
            raise LLMProviderError(
                "The OpenAI SDK is missing. Install Orpheus dependencies using uv sync."
            ) from exc

        self.model = settings.openai_model
        self.client = OpenAI(
            api_key=settings.openai_api_key.get_secret_value(),
            timeout=settings.llm_timeout_seconds,
            max_retries=2,
        )

    def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
    ) -> T:
        started = time.perf_counter()
        logger.info("OpenAI request: model=%s", self.model)
        try:
            completion = self.client.chat.completions.parse(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                response_format=response_model,
            )
            logger.info("OpenAI response: duration=%.1fs", time.perf_counter() - started)
            message = completion.choices[0].message
            if message.refusal:
                raise LLMProviderError(f"The model refused the request: {message.refusal}")
            if message.parsed is None:
                raise LLMProviderError(
                    "The OpenAI response did not contain parsed structured output."
                )
            return message.parsed
        except LLMProviderError:
            raise
        except ValidationError as exc:
            raise LLMProviderError(
                f"OpenAI returned data that failed schema validation: {exc}"
            ) from exc
        except Exception as exc:
            raise LLMProviderError(f"OpenAI request failed: {type(exc).__name__}: {exc}") from exc
