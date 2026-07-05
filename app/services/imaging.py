"""Imaging service (FR-018): reports and findings."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.database.models.upload import ImagingReport
from app.repositories.upload import ImagingRepository


class ImagingService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = ImagingRepository(session)

    async def list_for_user(self, user_id: uuid.UUID) -> list[ImagingReport]:
        return await self._repo.list_for_user(user_id)

    async def get(self, report_id: uuid.UUID, user_id: uuid.UUID) -> ImagingReport:
        report = await self._repo.get_for_user(report_id, user_id)
        if report is None:
            raise NotFoundError("Imaging report not found.")
        return report
