"""Google Gemini REST API adapter using the caller's BYOK key server-side only."""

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


class GeminiRestAdapter:
    """Google Gemini REST API adapter (server-side BYOK only, never logs keys)."""

    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.gemini_api_base_url
        self._timeout = httpx.Timeout(settings.gemini_timeout_seconds, connect=10.0)

    def validate_key(self, api_key: str) -> bool:
        try:
            with httpx.Client(timeout=httpx.Timeout(10.0)) as client:
                response = client.get(
                    f"{self._base_url}/models",
                    headers={"x-goog-api-key": api_key},
                    params={"pageSize": "1"},
                )
        except httpx.HTTPError as exc:
            raise ProviderError(
                "Could not reach Gemini to validate your API key. Please retry."
            ) from exc
        if response.status_code in (400, 401, 403):
            return False
        if response.status_code >= 400:
            raise ProviderError(translate_provider_http_error("Gemini", response.status_code))
        return True

    def list_available_models(self, api_key: str) -> list[str]:
        """Return text-capable Gemini model IDs currently available to this API key."""
        try:
            with httpx.Client(timeout=httpx.Timeout(10.0)) as client:
                response = client.get(
                    f"{self._base_url}/models",
                    headers={"x-goog-api-key": api_key},
                    params={"pageSize": "100"},
                )
        except httpx.HTTPError as exc:
            raise ProviderError("Could not reach Gemini to list available models.") from exc
        if response.status_code >= 400:
            raise ProviderError(translate_provider_http_error("Gemini", response.status_code))

        data: dict[str, Any] = response.json()
        raw_models = data.get("models", [])
        if not isinstance(raw_models, list):
            return []

        excluded = (
            "embedding",
            "imagen",
            "veo",
            "tts",
            "audio",
            "live",
            "aqa",
            "robotics",
            "computer-use",
            "deep-research",
            "thinking",
        )
        models: list[str] = []
        for entry in raw_models:
            if not isinstance(entry, dict):
                continue
            methods = entry.get("supportedGenerationMethods", [])
            if not isinstance(methods, list) or "generateContent" not in methods:
                continue
            raw_name = str(entry.get("name", ""))
            model_id = raw_name.removeprefix("models/").strip()
            lowered = model_id.lower()
            if (
                model_id
                and lowered.startswith("gemini")
                and not any(tag in lowered for tag in excluded)
            ):
                models.append(model_id)

        def _rank(name: str) -> tuple[int, int, str]:
            low = name.lower()
            is_preview = 1 if ("preview" in low or "exp" in low) else 0
            tier = 0 if "flash" in low else (1 if "pro" not in low else 2)
            return (tier, is_preview, name)

        # Put fast stable Flash models first (ideal for free-tier speed)
        unique = set(models)
        return sorted(unique, key=lambda n: (_rank(n)[0], _rank(n)[1], tuple(-ord(c) for c in n)))

    def generate_instagram_posts(self, api_key: str, payload: GenerationInput) -> GenerationResult:
        url = f"{self._base_url}/models/{payload.model}:generateContent"
        body: dict[str, Any] = {
            "contents": [{"parts": [{"text": build_instagram_prompt(payload)}]}],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 2048,
                "responseMimeType": "application/json",
            },
        }
        try:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.post(
                    url,
                    headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                    json=body,
                )
        except httpx.TimeoutException as exc:
            raise ProviderError("Gemini request timed out. Please try again.") from exc
        except httpx.HTTPError as exc:
            raise ProviderError("Could not reach Gemini. Please try again.") from exc

        if response.status_code >= 400:
            raise ProviderError(translate_provider_http_error("Gemini", response.status_code))

        data: dict[str, Any] = response.json()
        candidates = data.get("candidates")
        if not isinstance(candidates, list) or not candidates:
            raise ProviderError("Gemini did not return any content candidates.")

        parts = candidates[0].get("content", {}).get("parts", [])
        raw_text = "".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))
        variations = extract_json_variations(raw_text)

        raw_usage = data.get("usageMetadata", {})
        usage_metadata: dict[str, Any] = {}
        if isinstance(raw_usage, dict):
            for key in ("promptTokenCount", "candidatesTokenCount", "totalTokenCount"):
                val = raw_usage.get(key)
                if isinstance(val, int):
                    usage_metadata[key] = val

        return GenerationResult(variations=variations, usage_metadata=usage_metadata)
