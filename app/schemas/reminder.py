"""Reminder, occurrence, and calendar schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import Field, model_validator

from app.core.constants import (
    CalendarEventType,
    Priority,
    ReminderType,
    ScheduleType,
)
from app.schemas.common import SchemaBase


class ReminderCreate(SchemaBase):
    title: str = Field(min_length=1, max_length=160)
    description: str | None = None
    reminder_type: ReminderType = ReminderType.CUSTOM
    schedule_type: ScheduleType
    interval_seconds: int | None = Field(default=None, gt=0)
    timezone: str = Field(default="UTC", max_length=64)
    start_at: datetime
    end_at: datetime | None = None
    priority: Priority = Priority.MEDIUM
    reason: str | None = None
    medical_context: str | None = None

    @model_validator(mode="after")
    def _check_consistency(self) -> ReminderCreate:
        if self.schedule_type is ScheduleType.CUSTOM_INTERVAL and not self.interval_seconds:
            raise ValueError("interval_seconds is required for a custom_interval schedule.")
        if self.end_at is not None and self.end_at <= self.start_at:
            raise ValueError("end_at must be after start_at.")
        return self


class ReminderUpdate(SchemaBase):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = None
    reminder_type: ReminderType | None = None
    priority: Priority | None = None
    reason: str | None = None
    medical_context: str | None = None
    active: bool | None = None
    end_at: datetime | None = None


class ReminderPublic(SchemaBase):
    id: uuid.UUID
    title: str
    description: str | None
    reminder_type: ReminderType
    schedule_type: ScheduleType
    interval_seconds: int | None
    timezone: str
    start_at: datetime
    end_at: datetime | None
    priority: Priority
    reason: str | None
    medical_context: str | None
    active: bool
    created_at: datetime


class OccurrencePublic(SchemaBase):
    scheduled_for: datetime
    executed_at: datetime | None = None
    completed: bool = False


class CalendarEventCreate(SchemaBase):
    title: str = Field(min_length=1, max_length=160)
    event_type: CalendarEventType = CalendarEventType.CUSTOM
    starts_at: datetime
    ends_at: datetime | None = None

    @model_validator(mode="after")
    def _check_range(self) -> CalendarEventCreate:
        if self.ends_at is not None and self.ends_at <= self.starts_at:
            raise ValueError("ends_at must be after starts_at.")
        return self


class CalendarEventPublic(SchemaBase):
    id: uuid.UUID
    reminder_id: uuid.UUID | None
    title: str
    event_type: CalendarEventType
    starts_at: datetime
    ends_at: datetime | None


class CalendarItemPublic(SchemaBase):
    """A unified calendar entry (explicit event or an expanded reminder fire)."""

    source: str
    title: str
    event_type: str
    starts_at: datetime
    ends_at: datetime | None
    reference_id: uuid.UUID


class CompleteOccurrenceRequest(SchemaBase):
    scheduled_for: datetime
