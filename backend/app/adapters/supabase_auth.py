"""Supabase JWT verification adapter (supports HS256 secret and JWKS)."""

from __future__ import annotations

from typing import Any, Protocol

import jwt
from jwt import PyJWKClient

from app.config import Settings
from app.domain.exceptions import ConfigurationError, UnauthorizedError
from app.domain.models import AuthenticatedUser


class TokenVerifier(Protocol):
    """Protocol for verifying bearer tokens into an AuthenticatedUser."""

    def verify(self, token: str) -> AuthenticatedUser: ...


class SupabaseJwtVerifier:
    """Verifies Supabase Auth access tokens without trusting unverified claims."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._jwk_client: PyJWKClient | None = None
        if settings.supabase_jwks_url and not settings.supabase_jwt_secret:
            self._jwk_client = PyJWKClient(settings.supabase_jwks_url)

    def verify(self, token: str) -> AuthenticatedUser:
        if not token or not token.strip():
            raise UnauthorizedError("Authentication token is required.")

        if not self._settings.has_jwt_config:
            raise ConfigurationError("Authentication verifier is not configured on the server.")

        try:
            payload: dict[str, Any]
            if self._settings.supabase_jwt_secret:
                payload = jwt.decode(
                    token,
                    self._settings.supabase_jwt_secret,
                    algorithms=["HS256"],
                    audience=self._settings.supabase_jwt_audience,
                    options={"require": ["sub", "exp"]},
                )
            else:
                assert self._jwk_client is not None
                signing_key = self._jwk_client.get_signing_key_from_jwt(token)
                payload = jwt.decode(
                    token,
                    signing_key.key,
                    algorithms=["RS256", "ES256"],
                    audience=self._settings.supabase_jwt_audience,
                    options={"require": ["sub", "exp"]},
                )
        except jwt.ExpiredSignatureError as exc:
            raise UnauthorizedError("Session has expired. Please sign in again.") from exc
        except jwt.PyJWTError as exc:
            raise UnauthorizedError("Invalid authentication token.") from exc

        subject = payload.get("sub")
        if not isinstance(subject, str) or not subject:
            raise UnauthorizedError("Invalid authentication token subject.")

        email = payload.get("email")
        return AuthenticatedUser(
            user_id=subject,
            email=email if isinstance(email, str) else "",
        )
