"""Laboratory service (FR-017, FR-019): reports, results, and trend timelines."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.database.models.upload import LaboratoryReport
from app.repositories.upload import LabRepository
from app.schemas.upload import LabTimeline, LabTimelinePoint


class LabService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = LabRepository(session)

    async def list_for_user(self, user_id: uuid.UUID) -> list[LaboratoryReport]:
        return await self._repo.list_for_user(user_id)

    async def get(self, report_id: uuid.UUID, user_id: uuid.UUID) -> LaboratoryReport:
        report = await self._repo.get_for_user(report_id, user_id)
        if report is None:
            raise NotFoundError("Laboratory report not found.")
        return report

    async def timeline(self, user_id: uuid.UUID, marker: str) -> LabTimeline:
        rows = await self._repo.marker_timeline(user_id, marker)
        points = [
            LabTimelinePoint(
                report_date=report.report_date,
                value=float(result.value) if result.value is not None else None,
                unit=result.unit,
                interpretation=result.interpretation,
            )
            for report, result in rows
        ]
        return LabTimeline(marker=marker, points=points)
