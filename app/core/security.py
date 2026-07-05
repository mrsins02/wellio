"""Security primitives: password hashing and JWT handling.

Password hashing uses Argon2id (memory-hard, resistant to GPU cracking). Access
tokens are short-lived JWTs; refresh tokens are opaque random strings whose hash
is persisted server-side so they can be revoked.
"""

from __future__ import annotations

import asyncio
import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any, Literal

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.core.config import Settings
from app.core.exceptions import TokenError

_password_hasher = PasswordHasher()

TokenType = Literal["access"]


def hash_password(password: str) -> str:
    """Return an Argon2id hash of ``password``."""
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify ``password`` against a stored Argon2 hash.

    Returns ``False`` for both mismatches and malformed hashes; callers should
    treat any falsy result as an authentication failure.
    """
    try:
        return _password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def needs_rehash(password_hash: str) -> bool:
    """Return ``True`` if the stored hash uses outdated parameters."""
    return _password_hasher.check_needs_rehash(password_hash)


async def hash_password_async(password: str) -> str:
    """Async :func:`hash_password`. Argon2 is CPU-bound and memory-hard, so it is
    run in a worker thread to avoid blocking the event loop."""
    return await asyncio.to_thread(hash_password, password)


async def verify_password_async(password: str, password_hash: str) -> bool:
    """Async :func:`verify_password`, offloaded to a worker thread."""
    return await asyncio.to_thread(verify_password, password, password_hash)


def create_access_token(
    settings: Settings,
    *,
    subject: uuid.UUID,
    extra_claims: dict[str, Any] | None = None,
) -> tuple[str, datetime]:
    """Create a signed access token for ``subject`` (the user id).

    Returns the encoded token and its absolute expiry (UTC).
    """
    now = datetime.now(UTC)
    expires_at = now + timedelta(minutes=settings.access_token_expire_minutes)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
        "jti": secrets.token_urlsafe(16),
    }
    if extra_claims:
        payload.update(extra_claims)
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, expires_at


def decode_access_token(settings: Settings, token: str) -> dict[str, Any]:
    """Decode and validate an access token, returning its claims.

    Raises:
        TokenError: If the token is expired, malformed, or the wrong type.
    """
    try:
        claims: dict[str, Any] = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.ExpiredSignatureError as exc:
        raise TokenError("Access token has expired.") from exc
    except jwt.PyJWTError as exc:
        raise TokenError("Access token is invalid.") from exc

    if claims.get("type") != "access":
        raise TokenError("Unexpected token type.")
    return claims


def generate_refresh_token() -> str:
    """Generate a cryptographically-strong opaque refresh token."""
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    """Hash a refresh token for storage (SHA-256; token has full entropy)."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
