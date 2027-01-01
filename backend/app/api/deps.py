"""FastAPI dependencies for auth, repository, AI adapters, and settings."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Header, Request

from app.adapters.ai_base import AIProviderAdapter
from app.adapters.repository import AppRepository
from app.adapters.supabase_auth import TokenVerifier
from app.config import Settings
from app.domain.exceptions import ForbiddenError, UnauthorizedError
from app.domain.models import AIProvider, AuthenticatedUser, UserRole


def get_app_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


def get_repo(request: Request) -> AppRepository:
    repo: AppRepository = request.app.state.repo
    return repo


def get_token_verifier(request: Request) -> TokenVerifier:
    verifier: TokenVerifier = request.app.state.token_verifier
    return verifier


def get_ai_adapters(request: Request) -> dict[AIProvider, AIProviderAdapter]:
    adapters: dict[AIProvider, AIProviderAdapter] = request.app.state.ai_adapters
    return adapters


def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
    verifier: Annotated[TokenVerifier, Depends(get_token_verifier)] = ...,  # type: ignore[assignment]
) -> AuthenticatedUser:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise UnauthorizedError("Missing Bearer authorization header.")
    token = authorization[7:].strip()
    return verifier.verify(token)


def require_super_admin(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> AuthenticatedUser:
    profile = repo.get_or_create_profile(user.user_id)
    if profile.role != UserRole.SUPER_ADMIN:
        raise ForbiddenError("Super Admin access is required.")
    return user.model_copy(update={"role": profile.role})
