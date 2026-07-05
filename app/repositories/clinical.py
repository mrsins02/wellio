"""Symptom, diagnosis, and physician-report repositories."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database.models.clinical import (
    Diagnosis,
    PhysicianReport,
    Prescription,
    Symptom,
)
from app.repositories.base import BaseRepository


class SymptomRepository(BaseRepository[Symptom]):
    model = Symptom

    async def list_for_user(self, user_id: uuid.UUID) -> list[Symptom]:
        result = await self.session.execute(
            select(Symptom)
            .where(Symptom.user_id == user_id, Symptom.deleted_at.is_(None))
            .order_by(Symptom.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_owned(self, symptom_id: uuid.UUID, user_id: uuid.UUID) -> Symptom | None:
        result = await self.session.execute(
            select(Symptom).where(
                Symptom.id == symptom_id,
                Symptom.user_id == user_id,
                Symptom.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()


class DiagnosisRepository(BaseRepository[Diagnosis]):
    model = Diagnosis

    async def list_for_user(self, user_id: uuid.UUID) -> list[Diagnosis]:
        result = await self.session.execute(
            select(Diagnosis)
            .where(Diagnosis.user_id == user_id)
            .options(selectinload(Diagnosis.prescriptions).selectinload(Prescription.items))
            .order_by(Diagnosis.diagnosed_at.desc().nullslast())
        )
        return list(result.scalars().all())

    async def get_detail(self, diagnosis_id: uuid.UUID) -> Diagnosis | None:
        result = await self.session.execute(
            select(Diagnosis)
            .where(Diagnosis.id == diagnosis_id)
            .options(selectinload(Diagnosis.prescriptions).selectinload(Prescription.items))
        )
        return result.scalar_one_or_none()


class PhysicianReportRepository(BaseRepository[PhysicianReport]):
    model = PhysicianReport

    async def latest_for_user(self, user_id: uuid.UUID) -> PhysicianReport | None:
        result = await self.session.execute(
            select(PhysicianReport)
            .where(PhysicianReport.user_id == user_id)
            .order_by(PhysicianReport.generated_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
