"""Chat (conversation/message) schemas."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import Field

from app.core.constants import Confidence, MessageRole, Urgency
from app.schemas.common import SchemaBase


class ConversationCreate(SchemaBase):
    title: str | None = Field(default=None, max_length=200)


class MessagePublic(SchemaBase):
    id: uuid.UUID
    role: MessageRole
    content: str
    model: str | None = None
    meta: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime


class ConversationPublic(SchemaBase):
    id: uuid.UUID
    title: str
    archived: bool
    created_at: datetime
    updated_at: datetime


class ConversationDetail(ConversationPublic):
    messages: list[MessagePublic] = Field(default_factory=list)


class SendMessageRequest(SchemaBase):
    content: str = Field(min_length=1, max_length=8000)


class SendMessageResponse(SchemaBase):
    """The persisted user message plus the assistant's reply."""

    user_message: MessagePublic
    assistant_message: MessagePublic
    confidence: Confidence
    urgency: Urgency
