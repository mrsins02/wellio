"""Notification endpoints (FR-016).

Purpose: read the in-app inbox, count unread, and mark notifications read.
Permissions: all endpoints require a valid access token and act on the caller's
own notifications. Notifications are created internally, so there is no create
endpoint.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Query

from app.api.deps import CurrentUser, DbSession
from app.schemas.common import DataResponse, MessageResponse
from app.schemas.notification import NotificationPublic, UnreadCount
from app.services.notification import NotificationService

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get(
    "",
    response_model=DataResponse[list[NotificationPublic]],
    summary="List my notifications",
)
async def list_notifications(
    current_user: CurrentUser,
    session: DbSession,
    unread_only: bool = Query(default=False),
) -> DataResponse[list[NotificationPublic]]:
    items = await NotificationService(session).list_for_user(
        current_user.id, unread_only=unread_only
    )
    return DataResponse(data=[NotificationPublic.model_validate(n) for n in items])


@router.get(
    "/unread-count",
    response_model=DataResponse[UnreadCount],
    summary="Count unread notifications",
)
async def unread_count(current_user: CurrentUser, session: DbSession) -> DataResponse[UnreadCount]:
    count = await NotificationService(session).unread_count(current_user.id)
    return DataResponse(data=UnreadCount(unread=count))


@router.post(
    "/{notification_id}/read",
    response_model=DataResponse[NotificationPublic],
    summary="Mark a notification read",
)
async def mark_read(
    notification_id: uuid.UUID, current_user: CurrentUser, session: DbSession
) -> DataResponse[NotificationPublic]:
    notification = await NotificationService(session).mark_read(notification_id, current_user.id)
    return DataResponse(data=NotificationPublic.model_validate(notification))


@router.post(
    "/read-all",
    response_model=MessageResponse,
    summary="Mark all notifications read",
)
async def mark_all_read(current_user: CurrentUser, session: DbSession) -> MessageResponse:
    updated = await NotificationService(session).mark_all_read(current_user.id)
    return MessageResponse(message=f"Marked {updated} notification(s) read.")
