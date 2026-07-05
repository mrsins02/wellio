"""Health Passport and its child medical-history tables.

The passport is the durable, always-current health profile for a user. Medical
history rows (conditions, medications, surgeries, ...) are retained per the
retention policy and are never hard-deleted through the normal API.
"""

from __future__ import annotations

import uuid
from datetime import date

from sqlalchemy import (
    Boolean,
    Date,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import (
    ActivityLevel,
    AlcoholUse,
    BiologicalSex,
    SmokingStatus,
)
from app.database.base import GUID, BaseModel, StrEnumType


class HealthPassport(BaseModel):
    """One health passport per user (FR-008)."""

    __tablename__ = "health_passports"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    biological_sex: Mapped[BiologicalSex] = mapped_column(
        StrEnumType(BiologicalSex, 10), default=BiologicalSex.UNKNOWN, nullable=False
    )
    gender_identity: Mapped[str | None] = mapped_column(String(32), nullable=True)
    height_cm: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    weight_kg: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    bmi: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    occupation: Mapped[str | None] = mapped_column(String(120), nullable=True)
    work_type: Mapped[str | None] = mapped_column(String(60), nullable=True)
    activity_level: Mapped[ActivityLevel] = mapped_column(
        StrEnumType(ActivityLevel, 16), default=ActivityLevel.UNKNOWN, nullable=False
    )
    sleep_hours: Mapped[float | None] = mapped_column(Numeric(4, 2), nullable=True)
    smoking: Mapped[SmokingStatus] = mapped_column(
        StrEnumType(SmokingStatus, 10), default=SmokingStatus.UNKNOWN, nullable=False
    )
    alcohol: Mapped[AlcoholUse] = mapped_column(
        StrEnumType(AlcoholUse, 12), default=AlcoholUse.UNKNOWN, nullable=False
    )
    stress_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    diet: Mapped[str | None] = mapped_column(String(120), nullable=True)
    health_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user: Mapped[User] = relationship(back_populates="passport")  # noqa: F821
    conditions: Mapped[list[ChronicCondition]] = relationship(
        back_populates="passport", cascade="all, delete-orphan"
    )
    allergies: Mapped[list[Allergy]] = relationship(
        back_populates="passport", cascade="all, delete-orphan"
    )
    medications: Mapped[list[Medication]] = relationship(
        back_populates="passport", cascade="all, delete-orphan"
    )
    surgeries: Mapped[list[Surgery]] = relationship(
        back_populates="passport", cascade="all, delete-orphan"
    )
    hospitalizations: Mapped[list[Hospitalization]] = relationship(
        back_populates="passport", cascade="all, delete-orphan"
    )
    family_history: Mapped[list[FamilyHistory]] = relationship(
        back_populates="passport", cascade="all, delete-orphan"
    )
    vaccinations: Mapped[list[Vaccination]] = relationship(
        back_populates="passport", cascade="all, delete-orphan"
    )
    goals: Mapped[list[HealthGoal]] = relationship(
        back_populates="passport", cascade="all, delete-orphan"
    )


class ChronicCondition(BaseModel):
    __tablename__ = "chronic_conditions"

    passport_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("health_passports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    disease_name: Mapped[str] = mapped_column(String(160), nullable=False)
    diagnosed_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str | None] = mapped_column(String(40), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    passport: Mapped[HealthPassport] = relationship(back_populates="conditions")


class Allergy(BaseModel):
    __tablename__ = "allergies"

    passport_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("health_passports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    allergy_type: Mapped[str | None] = mapped_column(String(40), nullable=True)
    allergen: Mapped[str] = mapped_column(String(160), nullable=False)
    severity: Mapped[str | None] = mapped_column(String(20), nullable=True)
    reaction: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    passport: Mapped[HealthPassport] = relationship(back_populates="allergies")


class Medication(BaseModel):
    __tablename__ = "medications"

    passport_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("health_passports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    medication_name: Mapped[str] = mapped_column(String(160), nullable=False)
    dose: Mapped[str | None] = mapped_column(String(60), nullable=True)
    unit: Mapped[str | None] = mapped_column(String(20), nullable=True)
    frequency: Mapped[str | None] = mapped_column(String(60), nullable=True)
    duration: Mapped[str | None] = mapped_column(String(60), nullable=True)
    prescribed_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    started_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    ended_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    passport: Mapped[HealthPassport] = relationship(back_populates="medications")


class Surgery(BaseModel):
    __tablename__ = "surgeries"

    passport_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("health_passports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    surgery_name: Mapped[str] = mapped_column(String(160), nullable=False)
    surgery_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    hospital: Mapped[str | None] = mapped_column(String(160), nullable=True)
    complications: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    passport: Mapped[HealthPassport] = relationship(back_populates="surgeries")


class Hospitalization(BaseModel):
    __tablename__ = "hospitalizations"

    passport_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("health_passports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    hospital: Mapped[str] = mapped_column(String(160), nullable=False)
    admission_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    discharge_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    diagnosis: Mapped[str | None] = mapped_column(Text, nullable=True)

    passport: Mapped[HealthPassport] = relationship(back_populates="hospitalizations")


class FamilyHistory(BaseModel):
    __tablename__ = "family_history"

    passport_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("health_passports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    relation: Mapped[str] = mapped_column(String(40), nullable=False)
    disease: Mapped[str] = mapped_column(String(160), nullable=False)
    age_of_onset: Mapped[int | None] = mapped_column(Integer, nullable=True)

    passport: Mapped[HealthPassport] = relationship(back_populates="family_history")


class Vaccination(BaseModel):
    __tablename__ = "vaccinations"

    passport_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("health_passports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    vaccine: Mapped[str] = mapped_column(String(160), nullable=False)
    dose: Mapped[str | None] = mapped_column(String(40), nullable=True)
    date: Mapped[date | None] = mapped_column(Date, nullable=True)

    passport: Mapped[HealthPassport] = relationship(back_populates="vaccinations")


class HealthGoal(BaseModel):
    __tablename__ = "health_goals"

    passport_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("health_passports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)

    passport: Mapped[HealthPassport] = relationship(back_populates="goals")


# Imported lazily by SQLAlchemy string relationships.
from app.database.models.user import User  # noqa: E402, F401
