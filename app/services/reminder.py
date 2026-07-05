"""Reminder and calendar services (FR-013, FR-014, FR-015).

Reminders are stored with UTC anchors and an IANA timezone; concrete fire times
are expanded on demand by the recurrence engine. Completing a reminder records a
:class:`ReminderOccurrence` for history.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ValidationError
from app.core.logging import get_logger
from app.database.models.reminder import (
    CalendarEvent,
    Reminder,
    ReminderOccurrence,
)
from app.repositories.reminder import CalendarEventRepository, ReminderRepository
from app.schemas.reminder import (
    CalendarEventCreate,
    ReminderCreate,
    ReminderUpdate,
)
from app.services import recurrence

logger = get_logger(__name__)


def _to_utc(value: datetime) -> datetime:
    """Normalise a datetime to timezone-aware UTC (naive is assumed UTC)."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


@dataclass(frozen=True, slots=True)
class CalendarItem:
    """A unified calendar entry from either an explicit event or a reminder fire."""

    source: str  # "event" | "reminder"
    title: str
    event_type: str
    starts_at: datetime
    ends_at: datetime | None
    reference_id: uuid.UUID


class ReminderService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._reminders = ReminderRepository(session)

    async def create(self, user_id: uuid.UUID, payload: ReminderCreate) -> Reminder:
        # Validate the timezone and schedule up front (raises on bad input).
        recurrence.resolve_timezone(payload.timezone)
        reminder = Reminder(
            user_id=user_id,
            title=payload.title,
            description=payload.description,
            reminder_type=payload.reminder_type,
            schedule_type=payload.schedule_type,
            interval_seconds=payload.interval_seconds,
            timezone=payload.timezone,
            start_at=_to_utc(payload.start_at),
            end_at=_to_utc(payload.end_at) if payload.end_at else None,
            priority=payload.priority,
            reason=payload.reason,
            medical_context=payload.medical_context,
        )
        await self._reminders.add(reminder)
        await self._session.refresh(reminder, attribute_names=["created_at", "updated_at"])
        logger.info("reminder_created", reminder_id=str(reminder.id), user_id=str(user_id))
        return reminder

    async def list_for_user(
        self, user_id: uuid.UUID, *, active_only: bool = False
    ) -> list[Reminder]:
        return await self._reminders.list_for_user(user_id, active_only=active_only)

    async def get(self, reminder_id: uuid.UUID, user_id: uuid.UUID) -> Reminder:
        reminder = await self._reminders.get_owned(reminder_id, user_id)
        if reminder is None:
            raise NotFoundError("Reminder not found.")
        return reminder

    async def update(
        self, reminder_id: uuid.UUID, user_id: uuid.UUID, payload: ReminderUpdate
    ) -> Reminder:
        reminder = await self.get(reminder_id, user_id)
        data = payload.model_dump(exclude_unset=True)
        if "end_at" in data and data["end_at"] is not None:
            data["end_at"] = _to_utc(data["end_at"])
            if data["end_at"] <= reminder.start_at:
                raise ValidationError("end_at must be after start_at.")
        for field, value in data.items():
            setattr(reminder, field, value)
        await self._session.flush()
        await self._session.refresh(reminder, attribute_names=["updated_at"])
        return reminder

    async def delete(self, reminder_id: uuid.UUID, user_id: uuid.UUID) -> None:
        reminder = await self.get(reminder_id, user_id)
        reminder.deleted_at = datetime.now(UTC)
        reminder.active = False
        await self._session.flush()

    async def upcoming_occurrences(
        self,
        reminder: Reminder,
        *,
        since: datetime | None = None,
        until: datetime | None = None,
        count: int = 10,
    ) -> list[datetime]:
        if not reminder.active:
            return []
        return recurrence.occurrences(
            schedule_type=reminder.schedule_type,
            start_at=reminder.start_at,
            timezone=reminder.timezone,
            interval_seconds=reminder.interval_seconds,
            since=since or datetime.now(UTC),
            until=until or reminder.end_at,
            count=count,
        )

    async def complete_occurrence(
        self, reminder_id: uuid.UUID, user_id: uuid.UUID, scheduled_for: datetime
    ) -> ReminderOccurrence:
        """Record that a specific scheduled fire was completed."""
        reminder = await self.get(reminder_id, user_id)
        occurrence = ReminderOccurrence(
            reminder_id=reminder.id,
            scheduled_for=_to_utc(scheduled_for),
            executed_at=datetime.now(UTC),
            completed=True,
        )
        self._session.add(occurrence)
        await self._session.flush()
        await self._session.refresh(occurrence, attribute_names=["created_at", "updated_at"])
        return occurrence


class CalendarService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._events = CalendarEventRepository(session)
        self._reminders = ReminderService(session)
        self._reminder_repo = ReminderRepository(session)

    async def add_event(self, user_id: uuid.UUID, payload: CalendarEventCreate) -> CalendarEvent:
        event = CalendarEvent(
            user_id=user_id,
            title=payload.title,
            event_type=payload.event_type,
            starts_at=_to_utc(payload.starts_at),
            ends_at=_to_utc(payload.ends_at) if payload.ends_at else None,
        )
        await self._events.add(event)
        return event

    async def delete_event(self, event_id: uuid.UUID, user_id: uuid.UUID) -> None:
        event = await self._events.get(event_id)
        if event is None or event.user_id != user_id or event.deleted_at is not None:
            raise NotFoundError("Calendar event not found.")
        event.deleted_at = datetime.now(UTC)
        await self._session.flush()

    async def window(
        self, user_id: uuid.UUID, *, start: datetime, end: datetime
    ) -> list[CalendarItem]:
        """Return explicit events plus reminder fires within ``[start, end]``."""
        start, end = _to_utc(start), _to_utc(end)
        if end <= start:
            raise ValidationError("The end of the window must be after the start.")

        items: list[CalendarItem] = [
            CalendarItem(
                source="event",
                title=event.title,
                event_type=event.event_type.value,
                starts_at=event.starts_at,
                ends_at=event.ends_at,
                reference_id=event.id,
            )
            for event in await self._events.list_for_user(user_id, start=start, end=end)
        ]

        for reminder in await self._reminder_repo.list_for_user(user_id, active_only=True):
            fires = await self._reminders.upcoming_occurrences(
                reminder, since=start, until=end, count=366
            )
            items.extend(
                CalendarItem(
                    source="reminder",
                    title=reminder.title,
                    event_type=reminder.reminder_type.value,
                    starts_at=fire,
                    ends_at=None,
                    reference_id=reminder.id,
                )
                for fire in fires
            )

        items.sort(key=lambda item: item.starts_at)
        return items
