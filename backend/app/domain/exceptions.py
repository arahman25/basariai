"""Typed domain errors mapped to safe HTTP responses."""

from __future__ import annotations


class AppError(Exception):
    """Base application error carrying a safe client-facing message."""

    status_code: int = 500
    code: str = "internal_error"

    def __init__(self, message: str, *, code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code


class UnauthorizedError(AppError):
    status_code = 401
    code = "unauthorized"


class ForbiddenError(AppError):
    status_code = 403
    code = "forbidden"


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"


class ValidationDomainError(AppError):
    status_code = 422
    code = "validation_error"


class ConflictError(AppError):
    status_code = 409
    code = "conflict"


class ProviderError(AppError):
    status_code = 502
    code = "provider_error"


class ConfigurationError(AppError):
    status_code = 503
    code = "configuration_error"
