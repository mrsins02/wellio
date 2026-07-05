"""User profile and settings service."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models.user import User, UserSettings
from app.repositories.session import SessionRepository
from app.repositories.user import UserSettingsRepository
from app.schemas.user import UserSettingsUpdate, UserUpdate

logger = get_logger(__name__)


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._settings_repo = UserSettingsRepository(session)
        self._sessions = SessionRepository(session)

    async def update_profile(self, user: User, payload: UserUpdate) -> User:
        """Apply a partial profile update."""
        data = payload.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(user, field, value)
        await self._session.flush()
        return user

    async def get_or_create_settings(self, user: User) -> UserSettings:
        """Return the user's settings, creating defaults on first access."""
        settings = await self._settings_repo.get_by_user(user.id)
        if settings is None:
            settings = UserSettings(user_id=user.id)
            await self._settings_repo.add(settings)
        return settings

    async def update_settings(self, user: User, payload: UserSettingsUpdate) -> UserSettings:
        settings = await self.get_or_create_settings(user)
        data = payload.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(settings, field, value)
        await self._session.flush()
        return settings

    async def delete_account(self, user: User) -> None:
        """Soft-delete the account and revoke all sessions (FR-030).

        Medical/audit history is retained per policy; the user row is anonymised
        at the credential level by deactivation + soft delete. Hard deletion of
        PII is handled by a separate, audited retention job.
        """
        user.is_active = False
        user.deleted_at = datetime.now(UTC)
        await self._sessions.revoke_all_for_user(user.id)
        await self._session.flush()
        logger.info("account_deleted", user_id=str(user.id))
