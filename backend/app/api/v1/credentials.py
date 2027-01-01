"""BYOK AI provider credential management endpoints (OpenAI & Gemini)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.adapters.ai_base import AIProviderAdapter
from app.adapters.repository import AppRepository
from app.api.deps import get_ai_adapters, get_current_user, get_repo
from app.domain.exceptions import ValidationDomainError
from app.domain.models import (
    AIProvider,
    AuthenticatedUser,
    CredentialStatus,
    CredentialStatusOut,
    CredentialUpsert,
)

router = APIRouter(prefix="/credentials", tags=["credentials"])

PROVIDER_LABELS: dict[AIProvider, str] = {
    AIProvider.OPENAI: "OpenAI",
    AIProvider.GEMINI: "Gemini",
}


@router.get("", response_model=list[CredentialStatusOut])
def list_credential_statuses(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> list[CredentialStatusOut]:
    """Return non-secret credential metadata for all supported providers."""
    return [
        repo.get_credential_status(user.user_id, provider=provider.value)
        for provider in (AIProvider.OPENAI, AIProvider.GEMINI)
    ]


@router.get("/{provider}", response_model=CredentialStatusOut)
def get_provider_credential_status(
    provider: AIProvider,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> CredentialStatusOut:
    """Return non-secret credential status metadata only (never the API key)."""
    return repo.get_credential_status(user.user_id, provider=provider.value)


@router.put("/{provider}", response_model=CredentialStatusOut)
def upsert_provider_credential(
    provider: AIProvider,
    payload: CredentialUpsert,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
    ai_adapters: Annotated[dict[AIProvider, AIProviderAdapter], Depends(get_ai_adapters)],
) -> CredentialStatusOut:
    """Validate and store the user's personal API key server-side in Vault."""
    cleaned_key = payload.api_key.strip()
    if not cleaned_key:
        raise ValidationDomainError("API key cannot be empty.")

    adapter = ai_adapters.get(provider)
    if adapter is None:
        raise ValidationDomainError(f"AI provider '{provider.value}' is not enabled.")

    label = PROVIDER_LABELS[provider]
    is_valid = adapter.validate_key(cleaned_key)
    if not is_valid:
        raise ValidationDomainError(
            f"{label} rejected this API key. Check that the key is active and enabled.",
            code="invalid_api_key",
        )

    status_out = repo.save_credential(
        user.user_id,
        cleaned_key,
        CredentialStatus.VALID,
        provider=provider.value,
    )
    repo.write_audit_log(
        user.user_id,
        "credential.upsert",
        "provider_credential",
        None,
        {"provider": provider.value, "key_last4": status_out.key_last4},
    )
    return status_out


@router.delete("/{provider}", response_model=CredentialStatusOut)
def revoke_provider_credential(
    provider: AIProvider,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> CredentialStatusOut:
    """Remove the user's API key from Vault and mark credential revoked."""
    status_out = repo.revoke_credential(user.user_id, provider=provider.value)
    repo.write_audit_log(
        user.user_id,
        "credential.revoke",
        "provider_credential",
        None,
        {"provider": provider.value},
    )
    return status_out
