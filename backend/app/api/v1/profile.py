"""User profile endpoints (Feature 002)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.adapters.repository import AppRepository
from app.api.deps import get_current_user, get_repo
from app.domain.models import AuthenticatedUser, ProfileOut, ProfileUpdate

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileOut)
def get_profile(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> ProfileOut:
    return repo.get_or_create_profile(user.user_id)


@router.patch("", response_model=ProfileOut)
def update_profile(
    payload: ProfileUpdate,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> ProfileOut:
    return repo.update_profile(user.user_id, payload)
