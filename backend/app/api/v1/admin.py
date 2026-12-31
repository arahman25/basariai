"""Platform Super Admin aggregate analytics endpoints (Feature 006)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.adapters.repository import AppRepository
from app.api.deps import get_repo, require_super_admin
from app.domain.models import AdminAnalyticsOut, AuthenticatedUser

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/analytics", response_model=AdminAnalyticsOut)
def get_admin_analytics(
    admin_user: Annotated[AuthenticatedUser, Depends(require_super_admin)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> AdminAnalyticsOut:
    """Return aggregate-only platform metrics; never exposes keys or private content."""
    repo.write_audit_log(admin_user.user_id, "admin.analytics.view", "analytics", None)
    return repo.get_admin_analytics()
