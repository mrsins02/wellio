"""Health Passport repository."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database.models.health import HealthPassport
from app.repositories.base import BaseRepository


class HealthPassportRepository(BaseRepository[HealthPassport]):
    model = HealthPassport

    async def get_by_user(
        self, user_id: uuid.UUID, *, with_children: bool = False
    ) -> HealthPassport | None:
        stmt = select(HealthPassport).where(HealthPassport.user_id == user_id)
        if with_children:
            stmt = stmt.options(
                selectinload(HealthPassport.allergies),
                selectinload(HealthPassport.conditions),
                selectinload(HealthPassport.medications),
                selectinload(HealthPassport.goals),
            )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
