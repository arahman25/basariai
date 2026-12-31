"""Replaceable AI provider adapter protocol and Google Gemini REST implementation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Protocol

import httpx

from app.config import Settings
from app.domain.exceptions import ProviderError
from app.domain.models import GenerationVariation, Language

LANGUAGE_LABELS: dict[Language, str] = {
    Language.EN: "English",
    Language.AR_MSA: "Modern Standard Arabic (Fusha)",
    Language.AR_EG: "Egyptian Arabic (Ammiya)",
}


@dataclass(frozen=True)
class GenerationInput:
    brand_name: str
    brand_description: str
    target_audience: str
    tone_of_voice: str
    brand_guidance: str
    language: Language
    tone: str
    brief: str
    constraints: str
    variation_count: int
    model: str


@dataclass(frozen=True)
class GenerationResult:
    variations: list[GenerationVariation]
    usage_metadata: dict[str, Any]


class AIProviderAdapter(Protocol):
    """Replaceable interface for text generation providers."""

    def validate_key(self, api_key: str) -> bool: ...
    def generate_instagram_posts(
        self, api_key: str, payload: GenerationInput
    ) -> GenerationResult: ...


def _build_prompt(payload: GenerationInput) -> str:
    language_label = LANGUAGE_LABELS[payload.language]
    tone = payload.tone or payload.tone_of_voice or "authentic and engaging"
    return (
        "You are a senior social media copywriter creating Instagram posts.\n"
        f"Write exactly {payload.variation_count} distinct Instagram post variations "
        f"in {language_label}.\n"
        "Return ONLY valid JSON matching this schema:\n"
        '{"variations": [{"caption": "string", "hashtags": ["#tag1", "#tag2"]}]}\n'
        "Rules:\n"
        "- Do not include markdown code fences or commentary outside JSON.\n"
        "- Include 5 to 12 relevant hashtags per variation.\n"
        "- Respect the brand context and user constraints strictly.\n\n"
        f"Brand name: {payload.brand_name}\n"
        f"Brand description: {payload.brand_description or 'N/A'}\n"
        f"Target audience: {payload.target_audience or 'General audience'}\n"
        f"Brand guidance: {payload.brand_guidance or 'N/A'}\n"
        f"Tone: {tone}\n"
        f"Brief: {payload.brief}\n"
        f"Constraints: {payload.constraints or 'None'}\n"
    )


def _extract_json_variations(raw_text: str) -> list[GenerationVariation]:
    """Validate untrusted provider text into structured GenerationVariation items."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = [line for line in cleaned.splitlines() if not line.strip().startswith("```")]
        cleaned = "\n".join(lines).strip()
    try:
        parsed: Any = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ProviderError("AI provider returned an unreadable response format.") from exc

    if not isinstance(parsed, dict) or not isinstance(parsed.get("variations"), list):
        raise ProviderError("AI provider response did not match the expected structure.")

    variations: list[GenerationVariation] = []
    for item in parsed["variations"]:
        if not isinstance(item, dict):
            continue
        caption = item.get("caption")
        hashtags_raw = item.get("hashtags", [])
        if not isinstance(caption, str) or not caption.strip():
            continue
        hashtags = (
            [str(tag).strip() for tag in hashtags_raw if str(tag).strip()][:30]
            if isinstance(hashtags_raw, list)
            else []
        )
        variations.append(GenerationVariation(caption=caption.strip(), hashtags=hashtags))

    if not variations:
        raise ProviderError("AI provider returned no usable post variations.")
    return variations


def _translate_http_error(status_code: int) -> str:
    if status_code in (400, 401, 403):
        return "Your Gemini API key appears invalid or lacks permission."
    if status_code == 429:
        return "Gemini rate limit or quota exceeded. Please try again later."
    if status_code == 404:
        return "The selected Gemini model is not available for your API key."
    return "Gemini could not complete the request right now. Please try again."


class GeminiRestAdapter:
    """Google Gemini REST API adapter using the caller's BYOK key server-side only."""

    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.gemini_api_base_url
        self._timeout = httpx.Timeout(settings.gemini_timeout_seconds)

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
            raise ProviderError(_translate_http_error(response.status_code))
        return True

    def generate_instagram_posts(self, api_key: str, payload: GenerationInput) -> GenerationResult:
        url = f"{self._base_url}/models/{payload.model}:generateContent"
        body: dict[str, Any] = {
            "contents": [{"parts": [{"text": _build_prompt(payload)}]}],
            "generationConfig": {
                "temperature": 0.7,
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
            raise ProviderError(_translate_http_error(response.status_code))

        data: dict[str, Any] = response.json()
        candidates = data.get("candidates")
        if not isinstance(candidates, list) or not candidates:
            raise ProviderError("Gemini did not return any content candidates.")

        parts = candidates[0].get("content", {}).get("parts", [])
        raw_text = "".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))
        variations = _extract_json_variations(raw_text)

        raw_usage = data.get("usageMetadata", {})
        usage_metadata: dict[str, Any] = {}
        if isinstance(raw_usage, dict):
            for key in ("promptTokenCount", "candidatesTokenCount", "totalTokenCount"):
                val = raw_usage.get(key)
                if isinstance(val, int):
                    usage_metadata[key] = val

        return GenerationResult(variations=variations, usage_metadata=usage_metadata)
