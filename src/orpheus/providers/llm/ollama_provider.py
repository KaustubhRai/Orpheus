"""Ollama implementation using its local /api/chat endpoint."""

from __future__ import annotations

import logging
import time
from typing import TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from orpheus.config.settings import Settings
from orpheus.providers.llm.base import LLMProviderError

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class OllamaProvider:
    def __init__(self, settings: Settings) -> None:
        self.model = settings.ollama_model
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.timeout = settings.llm_timeout_seconds
        self.think = settings.ollama_think

    def supports_thinking(self) -> bool:
        """Ask Ollama whether the model has a thinking mode; False when it cannot be determined."""
        try:
            response = httpx.post(
                f"{self.base_url}/api/show", json={"model": self.model}, timeout=5.0
            )
            response.raise_for_status()
            return "thinking" in response.json().get("capabilities", [])
        except (httpx.HTTPError, ValueError, AttributeError, TypeError):
            return False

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
        if self.think is not None:
            payload["think"] = self.think
        started = time.perf_counter()
        try:
            url = httpx.URL(self.base_url)
            # netloc excludes any credentials embedded in the configured URL.
            logger.info(
                "Ollama request: endpoint=%s://%s model=%s think=%s timeout=%.0fs",
                url.scheme,
                url.netloc.decode("ascii"),
                self.model,
                "model default" if self.think is None else self.think,
                self.timeout,
            )
            response = httpx.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            response_body = response.json()
            if not isinstance(response_body, dict):
                raise LLMProviderError("Ollama returned an unexpected response structure.")
            logger.info(
                "Ollama response: served_model=%s duration=%.1fs prompt_tokens=%s output_tokens=%s",
                response_body.get("model"),
                time.perf_counter() - started,
                response_body.get("prompt_eval_count"),
                response_body.get("eval_count"),
            )
            message = response_body.get("message")
            if not isinstance(message, dict):
                raise LLMProviderError("Ollama response is missing its message object.")
            content = message.get("content")
            if not isinstance(content, str) or not content.strip():
                raise LLMProviderError("Ollama returned an empty structured response.")
            parse_started = time.perf_counter()
            parsed = response_model.model_validate_json(content)
            logger.info(
                "Ollama output parsed: duration=%.1fms",
                (time.perf_counter() - parse_started) * 1000,
            )
            return parsed
        except LLMProviderError:
            raise
        except ValidationError as exc:
            raise LLMProviderError(f"Ollama output failed schema validation: {exc}") from exc
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text[:500]
            raise LLMProviderError(
                f"Ollama returned HTTP {exc.response.status_code}: {detail}"
            ) from exc
        except httpx.TimeoutException as exc:
            raise LLMProviderError(
                f"Ollama did not respond within {self.timeout:.0f}s using model {self.model}. "
                "Increase ORPHEUS_LLM_TIMEOUT_SECONDS or use a smaller model."
            ) from exc
        except httpx.HTTPError as exc:
            raise LLMProviderError(f"Could not reach Ollama at {self.base_url}: {exc}") from exc
        except ValueError as exc:
            raise LLMProviderError(f"Ollama returned invalid JSON: {exc}") from exc
