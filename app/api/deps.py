"""FastAPI dependency providers (dependency injection).

Wires the request scope: settings, database session (unit of work), Redis,
and the authenticated user resolved from the bearer token.
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.exceptions import AuthenticationError, PermissionDeniedError, TokenError
from app.core.security import decode_access_token
from app.database.models.user import User
from app.database.session import session_scope
from app.repositories.user import UserRepository

_bearer = HTTPBearer(auto_error=False, description="JWT access token")


def get_app_settings() -> Settings:
    return get_settings()


SettingsDep = Annotated[Settings, Depends(get_app_settings)]


async def get_db_session() -> AsyncIterator[AsyncSession]:
    """Provide a request-scoped session; commit on success, rollback on error."""
    async for session in session_scope():
        yield session


DbSession = Annotated[AsyncSession, Depends(get_db_session)]


def get_redis(request: Request) -> Redis:
    redis: Redis = request.app.state.redis
    return redis


RedisDep = Annotated[Redis, Depends(get_redis)]


async def get_current_user(
    session: DbSession,
    settings: SettingsDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    """Resolve the authenticated, active user from the bearer token."""
    if credentials is None or not credentials.credentials:
        raise AuthenticationError("Authentication credentials were not provided.")

    claims = decode_access_token(settings, credentials.credentials)
    try:
        user_id = claims["sub"]
    except KeyError as exc:
        raise TokenError("Token is missing the subject claim.") from exc

    try:
        parsed_id = uuid.UUID(user_id)
    except (ValueError, TypeError) as exc:
        raise TokenError("Token subject is malformed.") from exc

    user = await UserRepository(session).get_active(parsed_id)
    if user is None:
        raise AuthenticationError("Account not found or inactive.")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_current_admin(user: CurrentUser) -> User:
    """Require the authenticated user to be an administrator."""
    if not user.is_admin:
        raise PermissionDeniedError("Administrator privileges are required.")
    return user


CurrentAdmin = Annotated[User, Depends(get_current_admin)]
