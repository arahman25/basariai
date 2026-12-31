"""FastAPI entry point for the Basari AI backend foundation."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and configure the FastAPI application instance."""
    resolved = settings or get_settings()

    application = FastAPI(
        title=resolved.app_name,
        version=resolved.app_version,
        description=(
            "Basari AI backend foundation. Future product endpoints will be versioned "
            "under /api/v1."
        ),
    )

    if resolved.cors_allowed_origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=list(resolved.cors_allowed_origins),
            allow_credentials=False,
            allow_methods=["GET", "OPTIONS"],
            allow_headers=["*"],
        )

    @application.get("/health", tags=["health"], summary="Liveness probe")
    def health() -> dict[str, str]:
        """Return a minimal liveness response without exposing internal config."""
        return {"status": "ok"}

    @application.get("/ready", tags=["health"], summary="Readiness probe")
    def ready() -> dict[str, str]:
        """Return process readiness only in Feature 001 (no external checks yet)."""
        return {"status": "ready"}

    return application


app = create_app()
