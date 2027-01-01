"""FastAPI entry point for the Basari AI backend (multi-provider OpenAI + Gemini BYOK)."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Annotated
from uuid import uuid4

from fastapi import Depends, FastAPI, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.adapters.ai_base import AIProviderAdapter
from app.adapters.gemini_adapter import GeminiRestAdapter
from app.adapters.openai_adapter import OpenAIRestAdapter
from app.adapters.repository import AppRepository, InMemoryRepository, SupabaseRepository
from app.adapters.supabase_auth import SupabaseJwtVerifier, TokenVerifier
from app.api.deps import get_current_user
from app.api.v1 import admin, brands, credentials, generations, profile
from app.config import Settings, get_settings
from app.domain.exceptions import AppError, ConfigurationError
from app.domain.models import AIProvider, AuthenticatedUser

logger = logging.getLogger("basari_ai")


def create_app(
    settings: Settings | None = None,
    *,
    repo: AppRepository | None = None,
    token_verifier: TokenVerifier | None = None,
    ai_adapters: dict[AIProvider, AIProviderAdapter] | None = None,
) -> FastAPI:
    """Build and configure the FastAPI application instance."""
    resolved = settings or get_settings()

    if repo is None:
        if resolved.has_supabase_db:
            resolved_repo: AppRepository = SupabaseRepository(resolved)
        elif resolved.is_production or not resolved.dev_allow_in_memory:
            missing = ", ".join(resolved.missing_production_vars()) or "SUPABASE_URL"
            raise ConfigurationError(
                f"Production mode refuses in-memory storage. Missing: {missing}"
            )
        else:
            logger.warning("Supabase env vars not set; using in-memory repository for dev/test.")
            resolved_repo = InMemoryRepository()
    else:
        resolved_repo = repo

    resolved_verifier: TokenVerifier = token_verifier or SupabaseJwtVerifier(resolved)
    resolved_ai: dict[AIProvider, AIProviderAdapter] = ai_adapters or {
        AIProvider.OPENAI: OpenAIRestAdapter(resolved),
        AIProvider.GEMINI: GeminiRestAdapter(resolved),
    }

    application = FastAPI(
        title=resolved.app_name,
        version=resolved.app_version,
        description=(
            "Basari AI API — text-first Instagram MVP with BYOK OpenAI (default) & Gemini "
            "and Supabase RLS."
        ),
        docs_url=None if resolved.is_production else "/docs",
        redoc_url=None if resolved.is_production else "/redoc",
    )

    application.state.settings = resolved
    application.state.repo = resolved_repo
    application.state.token_verifier = resolved_verifier
    application.state.ai_adapters = resolved_ai

    if resolved.cors_allowed_origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=list(resolved.cors_allowed_origins),
            allow_credentials=False,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"],
            expose_headers=["X-Request-ID"],
        )

    @application.middleware("http")
    async def attach_request_id(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        req_id = request.headers.get("X-Request-ID") or str(uuid4())
        request.state.request_id = req_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = req_id
        return response

    @application.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message}},
        )

    @application.get("/health", tags=["health"], summary="Liveness probe")
    def health() -> dict[str, str]:
        """Return a minimal liveness response without exposing internal config."""
        return {"status": "ok"}

    @application.get("/ready", tags=["health"], summary="Readiness probe")
    def ready() -> Response:
        """Verify runtime readiness (in production, confirms required config exists)."""
        if resolved.is_production and resolved.missing_production_vars():
            return JSONResponse(status_code=503, content={"status": "not_ready"})
        return JSONResponse(status_code=200, content={"status": "ready"})

    @application.get("/api/v1/models", tags=["meta"], summary="Allowed AI providers and models")
    def list_allowed_models() -> dict[str, object]:
        default_provider = (
            AIProvider.GEMINI.value
            if resolved.default_provider == AIProvider.GEMINI.value
            else AIProvider.OPENAI.value
        )
        return {
            "default_provider": default_provider,
            "providers": {
                AIProvider.OPENAI.value: {
                    "default": resolved.default_openai_model,
                    "models": list(resolved.allowed_openai_models),
                },
                AIProvider.GEMINI.value: {
                    "default": resolved.default_gemini_model,
                    "models": list(resolved.allowed_gemini_models),
                },
            },
        }

    @application.get(
        "/api/v1/models/available",
        tags=["meta"],
        summary="Live models available for the user's connected BYOK key",
    )
    def list_live_models(
        provider: Annotated[AIProvider, Query()] = AIProvider.OPENAI,
        user: Annotated[AuthenticatedUser, Depends(get_current_user)] = ...,  # type: ignore[assignment]
    ) -> dict[str, object]:
        api_key = resolved_repo.get_decrypted_credential(user.user_id, provider=provider.value)
        if not api_key:
            return {"provider": provider.value, "models": [], "source": "none"}
        adapter = resolved_ai.get(provider)
        if adapter is None:
            return {"provider": provider.value, "models": [], "source": "none"}
        live_models = adapter.list_available_models(api_key)
        return {"provider": provider.value, "models": live_models, "source": "live"}

    api_prefix = "/api/v1"
    application.include_router(profile.router, prefix=api_prefix)
    application.include_router(credentials.router, prefix=api_prefix)
    application.include_router(brands.router, prefix=api_prefix)
    application.include_router(generations.router, prefix=api_prefix)
    application.include_router(admin.router, prefix=api_prefix)

    return application


app = create_app()
