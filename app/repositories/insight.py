"""Health-score and AI-insight repositories."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from app.database.models.insight import AiInsight, HealthScore
from app.repositories.base import BaseRepository


class HealthScoreRepository(BaseRepository[HealthScore]):
    model = HealthScore

    async def latest_for_user(self, user_id: uuid.UUID) -> HealthScore | None:
        result = await self.session.execute(
            select(HealthScore)
            .where(HealthScore.user_id == user_id)
            .order_by(HealthScore.calculated_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()


class InsightRepository(BaseRepository[AiInsight]):
    model = AiInsight

    async def recent_for_user(self, user_id: uuid.UUID, *, limit: int = 5) -> list[AiInsight]:
        result = await self.session.execute(
            select(AiInsight)
            .where(AiInsight.user_id == user_id)
            .order_by(AiInsight.generated_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
