"""Reminder and calendar repositories."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import select

from app.database.models.reminder import CalendarEvent, Reminder
from app.repositories.base import BaseRepository


class ReminderRepository(BaseRepository[Reminder]):
    model = Reminder

    async def get_owned(self, reminder_id: uuid.UUID, user_id: uuid.UUID) -> Reminder | None:
        result = await self.session.execute(
            select(Reminder).where(
                Reminder.id == reminder_id,
                Reminder.user_id == user_id,
                Reminder.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: uuid.UUID,
        *,
        active_only: bool = False,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Reminder]:
        stmt = select(Reminder).where(Reminder.user_id == user_id, Reminder.deleted_at.is_(None))
        if active_only:
            stmt = stmt.where(Reminder.active.is_(True))
        stmt = stmt.order_by(Reminder.start_at).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class CalendarEventRepository(BaseRepository[CalendarEvent]):
    model = CalendarEvent

    async def list_for_user(
        self,
        user_id: uuid.UUID,
        *,
        start: datetime,
        end: datetime,
    ) -> list[CalendarEvent]:
        result = await self.session.execute(
            select(CalendarEvent)
            .where(
                CalendarEvent.user_id == user_id,
                CalendarEvent.deleted_at.is_(None),
                CalendarEvent.starts_at >= start,
                CalendarEvent.starts_at <= end,
            )
            .order_by(CalendarEvent.starts_at)
        )
        return list(result.scalars().all())
