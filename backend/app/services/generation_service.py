"""Content generation orchestration service (idempotency, BYOK, snapshots)."""

from __future__ import annotations

from app.adapters.gemini_adapter import AIProviderAdapter, GenerationInput
from app.adapters.repository import AppRepository
from app.config import Settings
from app.domain.exceptions import ProviderError, ValidationDomainError
from app.domain.models import GenerateRequest, GenerationOut, GenerationStatus


def run_instagram_generation(
    *,
    user_id: str,
    payload: GenerateRequest,
    idempotency_key: str | None,
    repo: AppRepository,
    ai_adapter: AIProviderAdapter,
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

    model = payload.model or settings.default_gemini_model
    if model not in settings.allowed_gemini_models:
        raise ValidationDomainError(
            f"Unsupported Gemini model '{model}'. Allowed models: "
            + ", ".join(settings.allowed_gemini_models)
        )

    # FR-AI-009: Missing or invalid user key strictly blocks generation (no platform fallback)
    api_key = repo.get_decrypted_credential(user_id, provider="gemini")
    if not api_key:
        raise ValidationDomainError(
            "Add and validate your own Gemini API key in Settings before generating content.",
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
            "provider": "gemini",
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
        result = ai_adapter.generate_instagram_posts(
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
