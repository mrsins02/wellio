"""Domain and application exceptions.

These map to a consistent JSON error envelope at the API boundary. Services and
repositories raise these instead of framework-specific ``HTTPException`` so the
lower layers stay transport-agnostic.
"""

from __future__ import annotations

from typing import Any


class WellioError(Exception):
    """Base class for all Wellio application errors.

    Attributes:
        code: Stable, machine-readable error code (e.g. ``user_not_found``).
        message: Human-readable, safe-to-expose message.
        status_code: HTTP status the API layer should return.
        details: Optional structured context (never contains secrets).
    """

    code: str = "internal_error"
    status_code: int = 500

    def __init__(
        self,
        message: str | None = None,
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message or self.__class__.__doc__ or self.code
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(WellioError):
    """The request payload failed a domain validation rule."""

    code = "validation_error"
    status_code = 422


class AuthenticationError(WellioError):
    """Authentication failed or credentials are missing/invalid."""

    code = "authentication_error"
    status_code = 401


class InvalidCredentialsError(AuthenticationError):
    """The supplied username or password is incorrect."""

    code = "invalid_credentials"


class TokenError(AuthenticationError):
    """A JWT or refresh token is missing, malformed, expired, or revoked."""

    code = "invalid_token"


class PermissionDeniedError(WellioError):
    """The authenticated principal lacks permission for this action."""

    code = "permission_denied"
    status_code = 403


class NotFoundError(WellioError):
    """The requested resource does not exist."""

    code = "not_found"
    status_code = 404


class ConflictError(WellioError):
    """The request conflicts with existing state (e.g. duplicate)."""

    code = "conflict"
    status_code = 409


class RateLimitError(WellioError):
    """Too many requests within the configured window."""

    code = "rate_limited"
    status_code = 429
