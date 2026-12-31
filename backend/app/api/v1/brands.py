"""Brand kit CRUD endpoints (Feature 004)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.adapters.repository import AppRepository
from app.api.deps import get_current_user, get_repo
from app.domain.models import AuthenticatedUser, BrandCreate, BrandOut, BrandUpdate

router = APIRouter(prefix="/brands", tags=["brands"])


@router.get("", response_model=list[BrandOut])
def list_brands(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> list[BrandOut]:
    return repo.list_brands(user.user_id)


@router.post("", response_model=BrandOut, status_code=status.HTTP_201_CREATED)
def create_brand(
    payload: BrandCreate,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> BrandOut:
    return repo.create_brand(user.user_id, payload)


@router.get("/{brand_id}", response_model=BrandOut)
def get_brand(
    brand_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> BrandOut:
    return repo.get_brand(user.user_id, brand_id)


@router.patch("/{brand_id}", response_model=BrandOut)
def update_brand(
    brand_id: str,
    payload: BrandUpdate,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> BrandOut:
    return repo.update_brand(user.user_id, brand_id, payload)


@router.delete("/{brand_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_brand(
    brand_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> Response:
    repo.delete_brand(user.user_id, brand_id)
    repo.write_audit_log(user.user_id, "brand.delete", "brand", brand_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
