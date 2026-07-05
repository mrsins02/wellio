"""Symptom service."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.database.models.clinical import Symptom
from app.repositories.clinical import SymptomRepository
from app.schemas.clinical import SymptomCreate


class SymptomService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._repo = SymptomRepository(session)

    async def list_for_user(self, user_id: uuid.UUID) -> list[Symptom]:
        return await self._repo.list_for_user(user_id)

    async def create(self, user_id: uuid.UUID, payload: SymptomCreate) -> Symptom:
        symptom = Symptom(
            user_id=user_id,
            symptom=payload.symptom,
            started_at=payload.started_at,
            duration=payload.duration,
            severity=payload.severity,
            notes=payload.notes,
        )
        await self._repo.add(symptom)
        await self._session.refresh(symptom, attribute_names=["created_at"])
        return symptom

    async def delete(self, symptom_id: uuid.UUID, user_id: uuid.UUID) -> None:
        symptom = await self._repo.get_owned(symptom_id, user_id)
        if symptom is None:
            raise NotFoundError("Symptom not found.")
        symptom.deleted_at = datetime.now(UTC)
        await self._session.flush()
