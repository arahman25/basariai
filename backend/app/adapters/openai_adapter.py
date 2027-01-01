"""OpenAI REST API adapter using the caller's BYOK key server-side only."""

from __future__ import annotations

from typing import Any

import httpx

from app.adapters.ai_base import (
    GenerationInput,
    GenerationResult,
    build_instagram_prompt,
    extract_json_variations,
    translate_provider_http_error,
)
from app.config import Settings
from app.domain.exceptions import ProviderError


class OpenAIRestAdapter:
    """OpenAI Chat Completions REST adapter (server-side BYOK only, never logs keys)."""

    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.openai_api_base_url
        self._timeout = httpx.Timeout(settings.openai_timeout_seconds, connect=10.0)

    def validate_key(self, api_key: str) -> bool:
        try:
            with httpx.Client(timeout=httpx.Timeout(10.0)) as client:
                response = client.get(
                    f"{self._base_url}/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                )
        except httpx.HTTPError as exc:
            raise ProviderError(
                "Could not reach OpenAI to validate your API key. Please retry."
            ) from exc
        if response.status_code in (401, 403):
            return False
        if response.status_code >= 400:
            raise ProviderError(translate_provider_http_error("OpenAI", response.status_code))
        return True

    def list_available_models(self, api_key: str) -> list[str]:
        """Return chat-capable OpenAI model IDs currently available to this API key."""
        try:
            with httpx.Client(timeout=httpx.Timeout(10.0)) as client:
                response = client.get(
                    f"{self._base_url}/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                )
        except httpx.HTTPError as exc:
            raise ProviderError("Could not reach OpenAI to list available models.") from exc
        if response.status_code >= 400:
            raise ProviderError(translate_provider_http_error("OpenAI", response.status_code))

        data: dict[str, Any] = response.json()
        raw_models = data.get("data", [])
        if not isinstance(raw_models, list):
            return []

        excluded = ("realtime", "audio", "transcribe", "tts", "embedding", "image", "search")
        models: list[str] = []
        for entry in raw_models:
            if not isinstance(entry, dict):
                continue
            model_id = str(entry.get("id", "")).strip()
            lowered = model_id.lower()
            if (
                model_id
                and (lowered.startswith("gpt-") or lowered.startswith("o"))
                and not any(tag in lowered for tag in excluded)
            ):
                models.append(model_id)
        return sorted(set(models), reverse=True)

    def generate_instagram_posts(self, api_key: str, payload: GenerationInput) -> GenerationResult:
        url = f"{self._base_url}/chat/completions"
        body: dict[str, Any] = {
            "model": payload.model,
            "temperature": 0.7,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": "You return strictly valid JSON matching the requested schema.",
                },
                {"role": "user", "content": build_instagram_prompt(payload)},
            ],
        }
        try:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.post(
                    url,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                    },
                    json=body,
                )
        except httpx.TimeoutException as exc:
            raise ProviderError("OpenAI request timed out. Please try again.") from exc
        except httpx.HTTPError as exc:
            raise ProviderError("Could not reach OpenAI. Please try again.") from exc

        if response.status_code >= 400:
            raise ProviderError(translate_provider_http_error("OpenAI", response.status_code))

        data: dict[str, Any] = response.json()
        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ProviderError("OpenAI did not return any content choices.")

        message = choices[0].get("message", {}) if isinstance(choices[0], dict) else {}
        raw_text = message.get("content", "") if isinstance(message, dict) else ""
        if not isinstance(raw_text, str) or not raw_text.strip():
            raise ProviderError("OpenAI returned an empty response.")

        variations = extract_json_variations(raw_text)

        raw_usage = data.get("usage", {})
        usage_metadata: dict[str, Any] = {}
        if isinstance(raw_usage, dict):
            mapping = {
                "prompt_tokens": "promptTokenCount",
                "completion_tokens": "candidatesTokenCount",
                "total_tokens": "totalTokenCount",
            }
            for src, dst in mapping.items():
                val = raw_usage.get(src)
                if isinstance(val, int):
                    usage_metadata[dst] = val

        return GenerationResult(variations=variations, usage_metadata=usage_metadata)
