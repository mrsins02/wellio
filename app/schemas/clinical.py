"""Symptom, doctor (diagnosis/prescription/report), and appointment schemas."""

from __future__ import annotations

import uuid
from datetime import date, datetime

from pydantic import Field

from app.core.constants import SymptomSeverity
from app.schemas.common import SchemaBase


# --- Symptoms ---
class SymptomCreate(SchemaBase):
    symptom: str = Field(min_length=1, max_length=200)
    started_at: datetime | None = None
    duration: str | None = Field(default=None, max_length=80)
    severity: SymptomSeverity | None = None
    notes: str | None = None


class SymptomPublic(SchemaBase):
    id: uuid.UUID
    symptom: str
    started_at: datetime | None
    duration: str | None
    severity: SymptomSeverity | None
    notes: str | None
    created_at: datetime


# --- Doctor: prescriptions & diagnoses ---
class PrescriptionItemCreate(SchemaBase):
    medication: str = Field(min_length=1, max_length=160)
    dose: str | None = Field(default=None, max_length=60)
    interval: str | None = Field(default=None, max_length=60)
    duration: str | None = Field(default=None, max_length=60)
    instructions: str | None = None
    reminder_enabled: bool = False


class PrescriptionCreate(SchemaBase):
    physician: str | None = Field(default=None, max_length=160)
    diagnosis: str = Field(min_length=1)
    diagnosed_at: date | None = None
    items: list[PrescriptionItemCreate] = Field(min_length=1)


class PrescriptionItemPublic(SchemaBase):
    id: uuid.UUID
    medication: str
    dose: str | None
    interval: str | None
    duration: str | None
    instructions: str | None
    reminder_enabled: bool


class PrescriptionPublic(SchemaBase):
    id: uuid.UUID
    physician: str | None
    items: list[PrescriptionItemPublic] = Field(default_factory=list)


class DiagnosisPublic(SchemaBase):
    id: uuid.UUID
    physician: str | None
    diagnosis: str
    diagnosed_at: date | None
    created_at: datetime
    prescriptions: list[PrescriptionPublic] = Field(default_factory=list)


class PhysicianReportPublic(SchemaBase):
    id: uuid.UUID
    report: str
    generated_at: datetime


# --- Appointments ---
class PhysicianResultPublic(SchemaBase):
    name: str
    specialty: str
    city: str | None
    clinic: str | None
    rating: float | None
    profile_url: str


class AppointmentSearchResponse(SchemaBase):
    specialty: str
    city: str | None
    results: list[PhysicianResultPublic] = Field(default_factory=list)
    note: str | None = None
