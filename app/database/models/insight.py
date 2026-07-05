"""Health score and AI insight models (FR-019, FR-020)."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import Confidence, Urgency
from app.database.base import GUID, BaseModel, StrEnumType


class HealthScore(BaseModel):
    """A point-in-time computed health score with an explanation."""

    __tablename__ = "health_scores"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    calculated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)


class AiInsight(BaseModel):
    """A surfaced AI insight with confidence and urgency (never a diagnosis)."""

    __tablename__ = "ai_insights"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    insight: Mapped[str] = mapped_column(Text, nullable=False)
    confidence: Mapped[Confidence] = mapped_column(
        StrEnumType(Confidence, 10), default=Confidence.MEDIUM, nullable=False
    )
    urgency: Mapped[Urgency] = mapped_column(
        StrEnumType(Urgency, 12), default=Urgency.ROUTINE, nullable=False
    )
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
