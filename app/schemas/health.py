"""Health Passport schemas."""

from __future__ import annotations

import uuid
from datetime import date, datetime

from pydantic import Field

from app.core.constants import (
    ActivityLevel,
    AlcoholUse,
    BiologicalSex,
    SmokingStatus,
)
from app.schemas.common import SchemaBase


class AllergyPublic(SchemaBase):
    id: uuid.UUID
    allergy_type: str | None
    allergen: str
    severity: str | None
    reaction: str | None
    notes: str | None


class ConditionPublic(SchemaBase):
    id: uuid.UUID
    disease_name: str
    diagnosed_at: date | None
    status: str | None
    notes: str | None


class MedicationPublic(SchemaBase):
    id: uuid.UUID
    medication_name: str
    dose: str | None
    unit: str | None
    frequency: str | None
    duration: str | None
    prescribed_by: str | None
    started_at: date | None
    ended_at: date | None
    active: bool


class GoalPublic(SchemaBase):
    id: uuid.UUID
    title: str
    description: str | None
    target_date: date | None
    status: str


class HealthPassportPublic(SchemaBase):
    """Full passport view (FR-008)."""

    id: uuid.UUID
    age: int | None
    biological_sex: BiologicalSex
    gender_identity: str | None
    height_cm: float | None
    weight_kg: float | None
    bmi: float | None
    occupation: str | None
    work_type: str | None
    activity_level: ActivityLevel
    sleep_hours: float | None
    smoking: SmokingStatus
    alcohol: AlcoholUse
    stress_level: int | None
    diet: str | None
    health_score: int | None
    ai_summary: str | None
    completed: bool
    updated_at: datetime

    allergies: list[AllergyPublic] = Field(default_factory=list)
    conditions: list[ConditionPublic] = Field(default_factory=list)
    medications: list[MedicationPublic] = Field(default_factory=list)
    goals: list[GoalPublic] = Field(default_factory=list)


class HealthPassportUpdate(SchemaBase):
    """Partial update of top-level passport fields.

    Height/weight drive BMI, which the service recomputes; ``bmi`` is therefore
    derived and not directly settable here.
    """

    age: int | None = Field(default=None, ge=0, le=130)
    biological_sex: BiologicalSex | None = None
    gender_identity: str | None = Field(default=None, max_length=32)
    height_cm: float | None = Field(default=None, gt=0, le=300)
    weight_kg: float | None = Field(default=None, gt=0, le=700)
    occupation: str | None = Field(default=None, max_length=120)
    work_type: str | None = Field(default=None, max_length=60)
    activity_level: ActivityLevel | None = None
    sleep_hours: float | None = Field(default=None, ge=0, le=24)
    smoking: SmokingStatus | None = None
    alcohol: AlcoholUse | None = None
    stress_level: int | None = Field(default=None, ge=0, le=10)
    diet: str | None = Field(default=None, max_length=120)


class InitializeStepRequest(SchemaBase):
    """One step of the conversational initialization flow (FR-006).

    The AI collects fields incrementally; each accepted step patches the passport
    and marks it ``completed`` once enough information exists.
    """

    updates: HealthPassportUpdate
    complete: bool = Field(
        default=False,
        description="Set true when enough information has been collected.",
    )
