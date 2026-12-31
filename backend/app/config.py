"""Environment-driven runtime settings for the Basari AI backend."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _parse_origins(raw: str) -> tuple[str, ...]:
    """Parse a comma-separated list of CORS origins, dropping blanks."""
    return tuple(origin.strip() for origin in raw.split(",") if origin.strip())


@dataclass(frozen=True)
class Settings:
    """Minimal configuration required for the Feature 001 foundation."""

    app_name: str
    app_version: str
    app_env: str
    cors_allowed_origins: tuple[str, ...]


def get_settings() -> Settings:
    """Load settings from process environment variables with safe defaults."""
    return Settings(
        app_name=os.getenv("APP_NAME", "Basari AI API"),
        app_version=os.getenv("APP_VERSION", "0.1.0"),
        app_env=os.getenv("APP_ENV", "development"),
        cors_allowed_origins=_parse_origins(
            os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")
        ),
    )
