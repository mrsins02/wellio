"""Conversation and message models (FR-011)."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import MessageRole
from app.database.base import GUID, BaseModel, JSONColumn, SoftDeleteMixin, StrEnumType


class Conversation(BaseModel, SoftDeleteMixin):
    """A persistent chat thread between a user and Wellio."""

    __tablename__ = "conversations"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), default="New conversation", nullable=False)
    archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    messages: Mapped[list[Message]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.created_at",
    )


class Message(BaseModel):
    """A single chat message and its AI metadata."""

    __tablename__ = "messages"

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[MessageRole] = mapped_column(
        StrEnumType(MessageRole, 12), nullable=False, index=True
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    token_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    model: Mapped[str | None] = mapped_column(String(80), nullable=True)
    # Non-sensitive metadata: tools used, confidence, urgency, memory hits.
    meta: Mapped[dict[str, Any]] = mapped_column(JSONColumn, default=dict, nullable=False)

    conversation: Mapped[Conversation] = relationship(back_populates="messages")
