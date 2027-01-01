"""Content generation orchestration service (multi-provider BYOK, idempotency, snapshots)."""

from __future__ import annotations

from app.adapters.ai_base import AIProviderAdapter, GenerationInput
from app.adapters.repository import AppRepository
from app.config import Settings
from app.domain.exceptions import ProviderError, ValidationDomainError
from app.domain.models import AIProvider, GenerateRequest, GenerationOut, GenerationStatus


def _allowed_models(provider: AIProvider, settings: Settings) -> tuple[str, tuple[str, ...]]:
    if provider == AIProvider.OPENAI:
        return settings.default_openai_model, settings.allowed_openai_models
    return settings.default_gemini_model, settings.allowed_gemini_models


def run_instagram_generation(
    *,
    user_id: str,
    payload: GenerateRequest,
    idempotency_key: str | None,
    repo: AppRepository,
    ai_adapters: dict[AIProvider, AIProviderAdapter],
    settings: Settings,
) -> GenerationOut:
    """Execute a brand-aware, BYOK-only Instagram caption/hashtag generation."""
    clean_idem = idempotency_key.strip() if idempotency_key and idempotency_key.strip() else None
    if clean_idem:
        existing = repo.find_generation_by_idempotency_key(user_id, clean_idem)
        if existing is not None:
            return existing

    # Verify brand ownership before checking credentials or calling provider
    brand = repo.get_brand(user_id, payload.brand_id)

    provider = payload.provider
    default_model, allowed_models = _allowed_models(provider, settings)
    model = payload.model or default_model
    if model not in allowed_models:
        raise ValidationDomainError(
            f"Unsupported {provider.value} model '{model}'. Allowed models: "
            + ", ".join(allowed_models)
        )

    adapter = ai_adapters.get(provider)
    if adapter is None:
        raise ValidationDomainError(f"AI provider '{provider.value}' is not enabled.")

    # FR-AI-009: Missing or invalid user key strictly blocks generation (no platform fallback)
    api_key = repo.get_decrypted_credential(user_id, provider=provider.value)
    if not api_key:
        provider_label = "OpenAI" if provider == AIProvider.OPENAI else "Gemini"
        raise ValidationDomainError(
            f"Add and validate your own {provider_label} API key in Settings before generating.",
            code="missing_api_key",
        )

    language = payload.language or brand.preferred_language
    brand_snapshot = {
        "name": brand.name,
        "description": brand.description,
        "target_audience": brand.target_audience,
        "tone_of_voice": brand.tone_of_voice,
        "preferred_language": brand.preferred_language.value,
        "guidance": brand.guidance,
    }

    generation = repo.create_generation(
        user_id,
        {
            "brand_id": brand.id,
            "platform": "instagram",
            "content_type": "caption_hashtags",
            "language": language.value,
            "tone": payload.tone.strip() or brand.tone_of_voice,
            "brief": payload.brief.strip(),
            "constraints": payload.constraints.strip(),
            "variation_count": payload.variation_count,
            "provider": provider.value,
            "model": model,
            "status": GenerationStatus.PROCESSING.value,
            "output_variations": [],
            "edited_text": None,
            "usage_metadata": {},
            "error_message_safe": None,
            "idempotency_key": clean_idem,
            "brand_snapshot": brand_snapshot,
        },
    )

    try:
        result = adapter.generate_instagram_posts(
            api_key,
            GenerationInput(
                brand_name=brand.name,
                brand_description=brand.description,
                target_audience=brand.target_audience,
                tone_of_voice=brand.tone_of_voice,
                brand_guidance=brand.guidance,
                language=language,
                tone=payload.tone.strip() or brand.tone_of_voice,
                brief=payload.brief.strip(),
                constraints=payload.constraints.strip(),
                variation_count=payload.variation_count,
                model=model,
            ),
        )
    except ProviderError as exc:
        return repo.finalize_generation(
            user_id,
            generation.id,
            {
                "status": GenerationStatus.FAILED.value,
                "error_message_safe": exc.message,
            },
        )

    first_text = ""
    if result.variations:
        first = result.variations[0]
        tags = " ".join(first.hashtags)
        first_text = f"{first.caption}\n\n{tags}".strip() if tags else first.caption

    return repo.finalize_generation(
        user_id,
        generation.id,
        {
            "status": GenerationStatus.SUCCEEDED.value,
            "output_variations": [v.model_dump() for v in result.variations],
            "edited_text": first_text,
            "usage_metadata": result.usage_metadata,
            "error_message_safe": None,
        },
    )
