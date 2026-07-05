"""Immutable audit log (privacy & compliance)."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import GUID, BaseModel, JSONColumn


class AuditLog(BaseModel):
    """Append-only record of a sensitive action.

    Retained for the compliance window even when the related account is deleted;
    never mutated or soft-deleted.
    """

    __tablename__ = "audit_logs"

    actor_id: Mapped[uuid.UUID | None] = mapped_column(GUID, nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    resource: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(256), nullable=True)
    context: Mapped[dict[str, Any]] = mapped_column(JSONColumn, default=dict, nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
