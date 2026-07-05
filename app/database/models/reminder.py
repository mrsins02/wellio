"""Reminder, occurrence, and calendar-event models (FR-013..FR-015)."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import (
    CalendarEventType,
    Priority,
    ReminderType,
    ScheduleType,
)
from app.database.base import GUID, BaseModel, SoftDeleteMixin, StrEnumType


class Reminder(BaseModel, SoftDeleteMixin):
    """A scheduled, optionally recurring reminder owned by a user."""

    __tablename__ = "reminders"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    reminder_type: Mapped[ReminderType] = mapped_column(
        StrEnumType(ReminderType, 20), default=ReminderType.CUSTOM, nullable=False
    )
    schedule_type: Mapped[ScheduleType] = mapped_column(
        StrEnumType(ScheduleType, 20), nullable=False
    )
    # Number of seconds between fires; required only for CUSTOM_INTERVAL schedules.
    interval_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    timezone: Mapped[str] = mapped_column(String(64), default="UTC", nullable=False)
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    end_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    priority: Mapped[Priority] = mapped_column(
        StrEnumType(Priority, 10), default=Priority.MEDIUM, nullable=False
    )
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    medical_context: Mapped[str | None] = mapped_column(Text, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    occurrences: Mapped[list[ReminderOccurrence]] = relationship(
        back_populates="reminder",
        cascade="all, delete-orphan",
        order_by="ReminderOccurrence.scheduled_for",
    )


class ReminderOccurrence(BaseModel):
    """A single materialised fire of a reminder and its completion state."""

    __tablename__ = "reminder_occurrences"

    reminder_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("reminders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    scheduled_for: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    executed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    reminder: Mapped[Reminder] = relationship(back_populates="occurrences")


class CalendarEvent(BaseModel, SoftDeleteMixin):
    """A calendar entry, optionally linked to a reminder (FR-015)."""

    __tablename__ = "calendar_events"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reminder_id: Mapped[uuid.UUID | None] = mapped_column(
        GUID,
        ForeignKey("reminders.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    event_type: Mapped[CalendarEventType] = mapped_column(
        StrEnumType(CalendarEventType, 20), default=CalendarEventType.CUSTOM, nullable=False
    )
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
