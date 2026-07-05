"""Notification schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from app.core.constants import NotificationType
from app.schemas.common import SchemaBase


class NotificationPublic(SchemaBase):
    id: uuid.UUID
    title: str
    body: str | None
    type: NotificationType
    read: bool
    read_at: datetime | None
    created_at: datetime


class UnreadCount(SchemaBase):
    unread: int
