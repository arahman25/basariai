"""BYOK Gemini API credential management endpoints (Feature 003)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.adapters.gemini_adapter import AIProviderAdapter
from app.adapters.repository import AppRepository
from app.api.deps import get_ai_adapter, get_current_user, get_repo
from app.domain.exceptions import ValidationDomainError
from app.domain.models import (
    AuthenticatedUser,
    CredentialStatus,
    CredentialStatusOut,
    CredentialUpsert,
)

router = APIRouter(prefix="/credentials", tags=["credentials"])


@router.get("/gemini", response_model=CredentialStatusOut)
def get_gemini_credential_status(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> CredentialStatusOut:
    """Return non-secret credential status metadata only (never the API key)."""
    return repo.get_credential_status(user.user_id, provider="gemini")


@router.put("/gemini", response_model=CredentialStatusOut)
def upsert_gemini_credential(
    payload: CredentialUpsert,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
    ai_adapter: Annotated[AIProviderAdapter, Depends(get_ai_adapter)],
) -> CredentialStatusOut:
    """Validate and store the user's personal Gemini API key server-side in Vault."""
    cleaned_key = payload.api_key.strip()
    if not cleaned_key:
        raise ValidationDomainError("API key cannot be empty.")

    is_valid = ai_adapter.validate_key(cleaned_key)
    if not is_valid:
        raise ValidationDomainError(
            "Gemini rejected this API key. Check that the key is active and enabled.",
            code="invalid_api_key",
        )

    status_out = repo.save_credential(
        user.user_id,
        cleaned_key,
        CredentialStatus.VALID,
        provider="gemini",
    )
    repo.write_audit_log(
        user.user_id,
        "credential.upsert",
        "provider_credential",
        None,
        {"provider": "gemini", "key_last4": status_out.key_last4},
    )
    return status_out


@router.delete("/gemini", response_model=CredentialStatusOut)
def revoke_gemini_credential(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> CredentialStatusOut:
    """Remove the user's Gemini API key from Vault and mark credential revoked."""
    status_out = repo.revoke_credential(user.user_id, provider="gemini")
    repo.write_audit_log(
        user.user_id,
        "credential.revoke",
        "provider_credential",
        None,
        {"provider": "gemini"},
    )
    return status_out
