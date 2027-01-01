"""Shared AI provider adapter protocol, prompt builder, and untrusted-output validation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Protocol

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
    """Replaceable interface for text generation providers (OpenAI, Gemini, etc.)."""

    def validate_key(self, api_key: str) -> bool: ...
    def list_available_models(self, api_key: str) -> list[str]: ...
    def generate_instagram_posts(
        self, api_key: str, payload: GenerationInput
    ) -> GenerationResult: ...


def build_instagram_prompt(payload: GenerationInput) -> str:
    """Build a structured prompt enforcing brand context, dialect, and JSON output."""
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


def extract_json_variations(raw_text: str) -> list[GenerationVariation]:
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


def translate_provider_http_error(provider_label: str, status_code: int) -> str:
    if status_code in (400, 401, 403):
        return f"Your {provider_label} API key appears invalid or lacks permission."
    if status_code == 429:
        return f"{provider_label} rate limit or quota exceeded. Please try again later."
    if status_code == 404:
        return f"The selected {provider_label} model is not available for your API key."
    return f"{provider_label} could not complete the request right now. Please try again."
