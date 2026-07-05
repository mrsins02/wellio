"""Dashboard and insight schemas (FR-020)."""

from __future__ import annotations

import uuid
from datetime import date, datetime

from pydantic import Field

from app.core.constants import Confidence, Priority, ReminderType, Urgency
from app.schemas.common import SchemaBase


class HealthScorePublic(SchemaBase):
    score: int
    calculated_at: datetime
    explanation: str | None


class InsightPublic(SchemaBase):
    id: uuid.UUID
    insight: str
    confidence: Confidence
    urgency: Urgency
    generated_at: datetime


class UpcomingReminder(SchemaBase):
    reminder_id: uuid.UUID
    title: str
    reminder_type: ReminderType
    priority: Priority
    next_fire_at: datetime


class RecentUpload(SchemaBase):
    id: uuid.UUID
    filename: str
    upload_type: str
    created_at: datetime


class RiskAlert(SchemaBase):
    marker: str
    message: str
    urgency: Urgency


class DashboardResponse(SchemaBase):
    health_score: HealthScorePublic | None
    passport_completion: int = Field(ge=0, le=100)
    upcoming_reminders: list[UpcomingReminder] = Field(default_factory=list)
    recent_uploads: list[RecentUpload] = Field(default_factory=list)
    insights: list[InsightPublic] = Field(default_factory=list)
    risk_alerts: list[RiskAlert] = Field(default_factory=list)


class TimelineItem(SchemaBase):
    kind: str
    title: str
    occurred_at: datetime
    detail: str | None = None


class ChartPoint(SchemaBase):
    at: date | None
    value: float | None


class ChartSeries(SchemaBase):
    marker: str
    unit: str | None
    points: list[ChartPoint] = Field(default_factory=list)
