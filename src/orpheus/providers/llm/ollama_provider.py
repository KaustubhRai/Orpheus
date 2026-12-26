"""Ollama implementation using its local /api/chat endpoint."""

from __future__ import annotations

from typing import TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from orpheus.config.settings import Settings
from orpheus.providers.llm.base import LLMProviderError


T = TypeVar("T", bound=BaseModel)


class OllamaProvider:
    def __init__(self, settings: Settings) -> None:
        self.model = settings.ollama_model
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.timeout = settings.llm_timeout_seconds

    def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
    ) -> T:
        payload = {
            "model": self.model,
            "stream": False,
            "format": response_model.model_json_schema(),
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            response = httpx.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            response_body = response.json()
            if not isinstance(response_body, dict):
                raise LLMProviderError("Ollama returned an unexpected response structure.")
            message = response_body.get("message")
            if not isinstance(message, dict):
                raise LLMProviderError("Ollama response is missing its message object.")
            content = message.get("content")
            if not isinstance(content, str) or not content.strip():
                raise LLMProviderError("Ollama returned an empty structured response.")
            return response_model.model_validate_json(content)
        except LLMProviderError:
            raise
        except ValidationError as exc:
            raise LLMProviderError(f"Ollama output failed schema validation: {exc}") from exc
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text[:500]
            raise LLMProviderError(
                f"Ollama returned HTTP {exc.response.status_code}: {detail}"
            ) from exc
        except httpx.HTTPError as exc:
            raise LLMProviderError(
                f"Could not reach Ollama at {self.base_url}: {exc}"
            ) from exc
        except ValueError as exc:
            raise LLMProviderError(f"Ollama returned invalid JSON: {exc}") from exc
