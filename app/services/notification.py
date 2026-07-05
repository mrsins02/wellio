"""Notification service (FR-016).

Notifications are produced internally (by reminders, lab follow-ups, AI
recommendations, ...) via :meth:`create`, and consumed by the user through the
read/mark-read endpoints. There is deliberately no public create endpoint.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import NotificationType
from app.core.exceptions import NotFoundError
from app.database.models.notification import Notification
from app.repositories.notification import NotificationRepository


class NotificationService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._repo = NotificationRepository(session)

    async def create(
        self,
        user_id: uuid.UUID,
        *,
        title: str,
        body: str | None = None,
        type: NotificationType = NotificationType.SYSTEM,
    ) -> Notification:
        notification = Notification(user_id=user_id, title=title, body=body, type=type)
        return await self._repo.add(notification)

    async def list_for_user(
        self, user_id: uuid.UUID, *, unread_only: bool = False
    ) -> list[Notification]:
        return await self._repo.list_for_user(user_id, unread_only=unread_only)

    async def unread_count(self, user_id: uuid.UUID) -> int:
        return await self._repo.count_unread(user_id)

    async def mark_read(self, notification_id: uuid.UUID, user_id: uuid.UUID) -> Notification:
        notification = await self._repo.get_owned(notification_id, user_id)
        if notification is None:
            raise NotFoundError("Notification not found.")
        if not notification.read:
            notification.read = True
            notification.read_at = datetime.now(UTC)
            await self._session.flush()
        return notification

    async def mark_all_read(self, user_id: uuid.UUID) -> int:
        return await self._repo.mark_all_read(user_id, read_at=datetime.now(UTC))
