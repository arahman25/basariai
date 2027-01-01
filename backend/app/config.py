"""Environment-driven runtime settings for the Basari AI backend."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _parse_csv(raw: str) -> tuple[str, ...]:
    """Parse a comma-separated environment string, dropping blanks."""
    return tuple(item.strip() for item in raw.split(",") if item.strip())


DEFAULT_ALLOWED_OPENAI_MODELS = (
    "gpt-4o-mini",
    "gpt-4.1-mini",
    "gpt-4o",
)

DEFAULT_ALLOWED_GEMINI_MODELS = (
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
)


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from process environment variables."""

    app_name: str
    app_version: str
    app_env: str
    cors_allowed_origins: tuple[str, ...]
    supabase_url: str
    supabase_service_role_key: str
    supabase_jwt_secret: str
    supabase_jwks_url: str
    supabase_jwt_audience: str
    default_provider: str
    default_openai_model: str
    allowed_openai_models: tuple[str, ...]
    openai_api_base_url: str
    openai_timeout_seconds: float
    default_gemini_model: str
    allowed_gemini_models: tuple[str, ...]
    gemini_api_base_url: str
    gemini_timeout_seconds: float
    dev_allow_in_memory: bool

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def has_supabase_db(self) -> bool:
        return bool(self.supabase_url and self.supabase_service_role_key)

    @property
    def has_jwt_config(self) -> bool:
        return bool(self.supabase_jwt_secret or self.supabase_jwks_url)

    def missing_production_vars(self) -> tuple[str, ...]:
        """Return required env vars missing for production operation."""
        missing: list[str] = []
        if not self.supabase_url:
            missing.append("SUPABASE_URL")
        if not self.supabase_service_role_key:
            missing.append("SUPABASE_SERVICE_ROLE_KEY")
        if not self.supabase_jwt_secret and not self.supabase_jwks_url:
            missing.append("SUPABASE_JWT_SECRET or SUPABASE_JWKS_URL")
        return tuple(missing)


def get_settings() -> Settings:
    """Load settings from process environment variables with safe defaults."""
    raw_openai_models = _parse_csv(os.getenv("ALLOWED_OPENAI_MODELS", ""))
    raw_gemini_models = _parse_csv(os.getenv("ALLOWED_GEMINI_MODELS", ""))
    supabase_url = os.getenv("SUPABASE_URL", "").rstrip("/")
    jwks_url = os.getenv("SUPABASE_JWKS_URL", "").strip()
    if not jwks_url and supabase_url:
        jwks_url = f"{supabase_url}/auth/v1/.well-known/jwks.json"

    return Settings(
        app_name=os.getenv("APP_NAME", "Basari AI API"),
        app_version=os.getenv("APP_VERSION", "0.3.0"),
        app_env=os.getenv("APP_ENV", "development"),
        cors_allowed_origins=_parse_csv(os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")),
        supabase_url=supabase_url,
        supabase_service_role_key=os.getenv("SUPABASE_SERVICE_ROLE_KEY", ""),
        supabase_jwt_secret=os.getenv("SUPABASE_JWT_SECRET", ""),
        supabase_jwks_url=jwks_url,
        supabase_jwt_audience=os.getenv("SUPABASE_JWT_AUDIENCE", "authenticated"),
        default_provider=os.getenv("DEFAULT_AI_PROVIDER", "openai").lower(),
        default_openai_model=os.getenv("DEFAULT_OPENAI_MODEL", "gpt-4o-mini"),
        allowed_openai_models=raw_openai_models or DEFAULT_ALLOWED_OPENAI_MODELS,
        openai_api_base_url=os.getenv("OPENAI_API_BASE_URL", "https://api.openai.com/v1").rstrip(
            "/"
        ),
        openai_timeout_seconds=float(os.getenv("OPENAI_TIMEOUT_SECONDS", "90")),
        default_gemini_model=os.getenv("DEFAULT_GEMINI_MODEL", "gemini-3.5-flash"),
        allowed_gemini_models=raw_gemini_models or DEFAULT_ALLOWED_GEMINI_MODELS,
        gemini_api_base_url=os.getenv(
            "GEMINI_API_BASE_URL", "https://generativelanguage.googleapis.com/v1beta"
        ).rstrip("/"),
        gemini_timeout_seconds=float(os.getenv("GEMINI_TIMEOUT_SECONDS", "90")),
        dev_allow_in_memory=os.getenv("DEV_ALLOW_IN_MEMORY", "true").lower() == "true",
    )
