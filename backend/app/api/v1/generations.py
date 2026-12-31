"""Instagram content generation & history endpoints (Feature 005)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query, Response, status

from app.adapters.gemini_adapter import AIProviderAdapter
from app.adapters.repository import AppRepository
from app.api.deps import get_ai_adapter, get_app_settings, get_current_user, get_repo
from app.config import Settings
from app.domain.models import (
    AuthenticatedUser,
    GenerateRequest,
    GenerationListOut,
    GenerationOut,
    GenerationStatus,
    GenerationUpdate,
)
from app.services.generation_service import run_instagram_generation

router = APIRouter(prefix="/generations", tags=["generations"])


@router.get("", response_model=GenerationListOut)
def list_generations(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
    brand_id: Annotated[str | None, Query()] = None,
    gen_status: Annotated[GenerationStatus | None, Query(alias="status")] = None,
    q: Annotated[str | None, Query(max_length=200)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> GenerationListOut:
    items, total = repo.list_generations(
        user.user_id,
        brand_id=brand_id,
        status=gen_status,
        query=q,
        limit=limit,
        offset=offset,
    )
    return GenerationListOut(items=items, total=total, limit=limit, offset=offset)


@router.post("", response_model=GenerationOut, status_code=status.HTTP_201_CREATED)
def create_generation(
    payload: GenerateRequest,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
    ai_adapter: Annotated[AIProviderAdapter, Depends(get_ai_adapter)],
    settings: Annotated[Settings, Depends(get_app_settings)],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> GenerationOut:
    return run_instagram_generation(
        user_id=user.user_id,
        payload=payload,
        idempotency_key=idempotency_key,
        repo=repo,
        ai_adapter=ai_adapter,
        settings=settings,
    )


@router.get("/{generation_id}", response_model=GenerationOut)
def get_generation(
    generation_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> GenerationOut:
    return repo.get_generation(user.user_id, generation_id)


@router.patch("/{generation_id}", response_model=GenerationOut)
def update_generation(
    generation_id: str,
    payload: GenerationUpdate,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> GenerationOut:
    return repo.update_generation(user.user_id, generation_id, payload)


@router.delete("/{generation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_generation(
    generation_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
) -> Response:
    repo.delete_generation(user.user_id, generation_id)
    repo.write_audit_log(user.user_id, "generation.delete", "generation", generation_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{generation_id}/regenerate", response_model=GenerationOut, status_code=201)
def regenerate_generation(
    generation_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[AppRepository, Depends(get_repo)],
    ai_adapter: Annotated[AIProviderAdapter, Depends(get_ai_adapter)],
    settings: Annotated[Settings, Depends(get_app_settings)],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> GenerationOut:
    prior = repo.get_generation(user.user_id, generation_id)
    req = GenerateRequest(
        brand_id=prior.brand_id,
        language=prior.language,
        tone=prior.tone,
        brief=prior.brief,
        constraints=prior.constraints,
        variation_count=prior.variation_count,
        model=prior.model,
    )
    return run_instagram_generation(
        user_id=user.user_id,
        payload=req,
        idempotency_key=idempotency_key,
        repo=repo,
        ai_adapter=ai_adapter,
        settings=settings,
    )
