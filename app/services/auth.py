"""Authentication service: registration, login, token rotation, logout.

Encapsulates all credential and session rules. Raises domain exceptions
(``app.core.exceptions``) that the API layer maps to HTTP responses.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import ConflictError, InvalidCredentialsError, TokenError
from app.core.logging import get_logger
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_password_async,
    hash_refresh_token,
    needs_rehash,
    verify_password_async,
)
from app.database.models.user import Session as SessionModel
from app.database.models.user import User
from app.repositories.session import SessionRepository
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenPair

logger = get_logger(__name__)


class AuthService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._session = session
        self._settings = settings
        self._users = UserRepository(session)
        self._sessions = SessionRepository(session)

    async def register(self, payload: RegisterRequest) -> User:
        """Create a new account (FR-001). Username must be unique."""
        if await self._users.username_exists(payload.username):
            raise ConflictError(
                "That username is already taken.",
                details={"field": "username"},
            )
        user = User(
            full_name=payload.full_name,
            username=payload.username,
            password_hash=await hash_password_async(payload.password),
        )
        await self._users.add(user)
        logger.info("user_registered", user_id=str(user.id))
        return user

    async def login(
        self,
        payload: LoginRequest,
        *,
        user_agent: str | None = None,
        ip_address: str | None = None,
    ) -> tuple[User, TokenPair]:
        """Authenticate and issue a token pair (FR-002)."""
        user = await self._users.get_by_username(payload.username)
        # Verify even when the user is missing to blunt username enumeration by timing.
        stored_hash = user.password_hash if user else _DUMMY_HASH
        password_ok = await verify_password_async(payload.password, stored_hash)

        if user is None or not password_ok or not user.is_active:
            raise InvalidCredentialsError("Incorrect username or password.")

        if needs_rehash(user.password_hash):
            user.password_hash = await hash_password_async(payload.password)

        user.last_login_at = datetime.now(UTC)
        tokens = await self._issue_tokens(user, user_agent=user_agent, ip_address=ip_address)
        logger.info("user_login", user_id=str(user.id))
        return user, tokens

    async def refresh(self, refresh_token: str) -> TokenPair:
        """Rotate a refresh token, revoking the presented one (FR-002)."""
        token_hash = hash_refresh_token(refresh_token)
        session_row = await self._sessions.get_by_token_hash(token_hash)
        if session_row is None or not self._is_session_valid(session_row):
            raise TokenError("Refresh token is invalid or expired.")

        user = await self._users.get_active(session_row.user_id)
        if user is None:
            raise TokenError("Account is no longer active.")

        # Rotate: revoke the old session and issue a fresh pair.
        await self._sessions.revoke(session_row)
        return await self._issue_tokens(user)

    async def logout(self, refresh_token: str) -> None:
        """Revoke the session behind a refresh token. Idempotent."""
        session_row = await self._sessions.get_by_token_hash(hash_refresh_token(refresh_token))
        if session_row is not None and not session_row.revoked:
            await self._sessions.revoke(session_row)

    async def _issue_tokens(
        self,
        user: User,
        *,
        user_agent: str | None = None,
        ip_address: str | None = None,
    ) -> TokenPair:
        access_token, expires_at = create_access_token(
            self._settings,
            subject=user.id,
            extra_claims={"is_admin": user.is_admin},
        )
        refresh_token = generate_refresh_token()
        self._session.add(
            SessionModel(
                user_id=user.id,
                refresh_token_hash=hash_refresh_token(refresh_token),
                user_agent=user_agent,
                ip_address=ip_address,
                expires_at=datetime.now(UTC)
                + timedelta(days=self._settings.refresh_token_expire_days),
            )
        )
        await self._session.flush()
        expires_in = int((expires_at - datetime.now(UTC)).total_seconds())
        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=max(0, expires_in),
        )

    @staticmethod
    def _is_session_valid(session_row: SessionModel) -> bool:
        # Postgres returns tz-aware datetimes; normalise to UTC defensively so
        # backends that hand back naive values still compare correctly.
        expires_at = session_row.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        return not session_row.revoked and expires_at > datetime.now(UTC)


# Pre-computed hash of a random value, used for constant-time login on unknown users.
_DUMMY_HASH = hash_password("wellio-timing-guard-do-not-use")
