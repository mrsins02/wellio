"""Reminder and calendar endpoints (FR-013, FR-014, FR-015).

Purpose: create and manage reminders, preview upcoming fire times, log
completions, and read a unified calendar window.
Permissions: all endpoints require a valid access token and operate only on the
caller's own reminders/events.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from fastapi import APIRouter, Query, status

from app.api.deps import CurrentUser, DbSession
from app.schemas.common import DataResponse, MessageResponse
from app.schemas.reminder import (
    CalendarEventCreate,
    CalendarEventPublic,
    CalendarItemPublic,
    CompleteOccurrenceRequest,
    OccurrencePublic,
    ReminderCreate,
    ReminderPublic,
    ReminderUpdate,
)
from app.services.reminder import CalendarService, ReminderService

router = APIRouter(tags=["reminders"])


@router.post(
    "/reminders",
    response_model=DataResponse[ReminderPublic],
    status_code=status.HTTP_201_CREATED,
    summary="Create a reminder",
)
async def create_reminder(
    payload: ReminderCreate, current_user: CurrentUser, session: DbSession
) -> DataResponse[ReminderPublic]:
    reminder = await ReminderService(session).create(current_user.id, payload)
    return DataResponse(data=ReminderPublic.model_validate(reminder))


@router.get(
    "/reminders",
    response_model=DataResponse[list[ReminderPublic]],
    summary="List my reminders",
)
async def list_reminders(
    current_user: CurrentUser,
    session: DbSession,
    active_only: bool = Query(default=False),
) -> DataResponse[list[ReminderPublic]]:
    reminders = await ReminderService(session).list_for_user(
        current_user.id, active_only=active_only
    )
    return DataResponse(data=[ReminderPublic.model_validate(r) for r in reminders])


@router.get(
    "/reminders/{reminder_id}",
    response_model=DataResponse[ReminderPublic],
    summary="Get a reminder",
)
async def get_reminder(
    reminder_id: uuid.UUID, current_user: CurrentUser, session: DbSession
) -> DataResponse[ReminderPublic]:
    reminder = await ReminderService(session).get(reminder_id, current_user.id)
    return DataResponse(data=ReminderPublic.model_validate(reminder))


@router.patch(
    "/reminders/{reminder_id}",
    response_model=DataResponse[ReminderPublic],
    summary="Update a reminder",
)
async def update_reminder(
    reminder_id: uuid.UUID,
    payload: ReminderUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> DataResponse[ReminderPublic]:
    reminder = await ReminderService(session).update(reminder_id, current_user.id, payload)
    return DataResponse(data=ReminderPublic.model_validate(reminder))


@router.delete(
    "/reminders/{reminder_id}",
    response_model=MessageResponse,
    summary="Delete a reminder",
)
async def delete_reminder(
    reminder_id: uuid.UUID, current_user: CurrentUser, session: DbSession
) -> MessageResponse:
    await ReminderService(session).delete(reminder_id, current_user.id)
    return MessageResponse(message="Reminder deleted.")


@router.get(
    "/reminders/{reminder_id}/occurrences",
    response_model=DataResponse[list[datetime]],
    summary="Preview upcoming fire times",
)
async def preview_occurrences(
    reminder_id: uuid.UUID,
    current_user: CurrentUser,
    session: DbSession,
    count: int = Query(default=10, ge=1, le=100),
) -> DataResponse[list[datetime]]:
    service = ReminderService(session)
    reminder = await service.get(reminder_id, current_user.id)
    fires = await service.upcoming_occurrences(reminder, count=count)
    return DataResponse(data=fires)


@router.post(
    "/reminders/{reminder_id}/complete",
    response_model=DataResponse[OccurrencePublic],
    summary="Mark a scheduled fire as completed",
)
async def complete_occurrence(
    reminder_id: uuid.UUID,
    payload: CompleteOccurrenceRequest,
    current_user: CurrentUser,
    session: DbSession,
) -> DataResponse[OccurrencePublic]:
    occurrence = await ReminderService(session).complete_occurrence(
        reminder_id, current_user.id, payload.scheduled_for
    )
    return DataResponse(data=OccurrencePublic.model_validate(occurrence))


@router.get(
    "/calendar",
    response_model=DataResponse[list[CalendarItemPublic]],
    summary="Get a calendar window (events + reminder fires)",
)
async def get_calendar(
    current_user: CurrentUser,
    session: DbSession,
    start: datetime = Query(description="Window start (ISO 8601)."),
    end: datetime = Query(description="Window end (ISO 8601)."),
) -> DataResponse[list[CalendarItemPublic]]:
    items = await CalendarService(session).window(current_user.id, start=start, end=end)
    return DataResponse(data=[CalendarItemPublic.model_validate(item) for item in items])


@router.post(
    "/calendar/events",
    response_model=DataResponse[CalendarEventPublic],
    status_code=status.HTTP_201_CREATED,
    summary="Add a calendar event",
)
async def add_calendar_event(
    payload: CalendarEventCreate, current_user: CurrentUser, session: DbSession
) -> DataResponse[CalendarEventPublic]:
    event = await CalendarService(session).add_event(current_user.id, payload)
    return DataResponse(data=CalendarEventPublic.model_validate(event))


@router.delete(
    "/calendar/events/{event_id}",
    response_model=MessageResponse,
    summary="Delete a calendar event",
)
async def delete_calendar_event(
    event_id: uuid.UUID, current_user: CurrentUser, session: DbSession
) -> MessageResponse:
    await CalendarService(session).delete_event(event_id, current_user.id)
    return MessageResponse(message="Calendar event deleted.")
