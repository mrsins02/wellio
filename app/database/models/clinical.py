"""Clinical models: symptoms, diagnoses, prescriptions, reports, appointments."""

from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import SymptomSeverity
from app.database.base import GUID, BaseModel, SoftDeleteMixin, StrEnumType


class Symptom(BaseModel, SoftDeleteMixin):
    """A symptom the user reported (FR-011 timeline input)."""

    __tablename__ = "symptoms"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    symptom: Mapped[str] = mapped_column(String(200), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration: Mapped[str | None] = mapped_column(String(80), nullable=True)
    severity: Mapped[SymptomSeverity | None] = mapped_column(
        StrEnumType(SymptomSeverity, 12), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class Diagnosis(BaseModel):
    """A physician diagnosis (immutable clinical record) (FR-022)."""

    __tablename__ = "diagnoses"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    physician: Mapped[str | None] = mapped_column(String(160), nullable=True)
    diagnosis: Mapped[str] = mapped_column(Text, nullable=False)
    diagnosed_at: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)

    prescriptions: Mapped[list[Prescription]] = relationship(
        back_populates="diagnosis", cascade="all, delete-orphan"
    )


class Prescription(BaseModel):
    """A prescription attached to a diagnosis (FR-022)."""

    __tablename__ = "prescriptions"

    diagnosis_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("diagnoses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    physician: Mapped[str | None] = mapped_column(String(160), nullable=True)

    diagnosis: Mapped[Diagnosis] = relationship(back_populates="prescriptions")
    items: Mapped[list[PrescriptionItem]] = relationship(
        back_populates="prescription", cascade="all, delete-orphan"
    )


class PrescriptionItem(BaseModel):
    """A single medication line on a prescription."""

    __tablename__ = "prescription_items"

    prescription_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("prescriptions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    medication: Mapped[str] = mapped_column(String(160), nullable=False)
    dose: Mapped[str | None] = mapped_column(String(60), nullable=True)
    interval: Mapped[str | None] = mapped_column(String(60), nullable=True)
    duration: Mapped[str | None] = mapped_column(String(60), nullable=True)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    reminder_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    prescription: Mapped[Prescription] = relationship(back_populates="items")


class PhysicianReport(BaseModel):
    """A generated physician summary snapshot (FR-021)."""

    __tablename__ = "physician_reports"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    report: Mapped[str] = mapped_column(Text, nullable=False)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )


class Appointment(BaseModel):
    """A saved physician appointment reference (FR-023)."""

    __tablename__ = "appointments"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    physician_name: Mapped[str] = mapped_column(String(160), nullable=False)
    specialty: Mapped[str | None] = mapped_column(String(120), nullable=True)
    city: Mapped[str | None] = mapped_column(String(120), nullable=True)
    appointment_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    source_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
