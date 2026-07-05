"""Upload, laboratory, and imaging repositories."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database.models.upload import (
    ImagingReport,
    LaboratoryReport,
    LaboratoryResult,
    Upload,
)
from app.repositories.base import BaseRepository


class UploadRepository(BaseRepository[Upload]):
    model = Upload

    async def get_owned(self, upload_id: uuid.UUID, user_id: uuid.UUID) -> Upload | None:
        result = await self.session.execute(
            select(Upload).where(
                Upload.id == upload_id,
                Upload.user_id == user_id,
                Upload.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_by_checksum(self, user_id: uuid.UUID, checksum: str) -> Upload | None:
        result = await self.session.execute(
            select(Upload).where(
                Upload.user_id == user_id,
                Upload.checksum == checksum,
                Upload.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self, user_id: uuid.UUID, *, limit: int = 100, offset: int = 0
    ) -> list[Upload]:
        result = await self.session.execute(
            select(Upload)
            .where(Upload.user_id == user_id, Upload.deleted_at.is_(None))
            .order_by(Upload.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())


class LabRepository(BaseRepository[LaboratoryReport]):
    model = LaboratoryReport

    async def list_for_user(self, user_id: uuid.UUID) -> list[LaboratoryReport]:
        result = await self.session.execute(
            select(LaboratoryReport)
            .where(LaboratoryReport.user_id == user_id)
            .options(selectinload(LaboratoryReport.results))
            .order_by(LaboratoryReport.report_date.desc().nullslast())
        )
        return list(result.scalars().all())

    async def get_for_user(
        self, report_id: uuid.UUID, user_id: uuid.UUID
    ) -> LaboratoryReport | None:
        result = await self.session.execute(
            select(LaboratoryReport)
            .where(LaboratoryReport.id == report_id, LaboratoryReport.user_id == user_id)
            .options(selectinload(LaboratoryReport.results))
        )
        return result.scalar_one_or_none()

    async def marker_timeline(
        self, user_id: uuid.UUID, marker: str
    ) -> list[tuple[LaboratoryReport, LaboratoryResult]]:
        result = await self.session.execute(
            select(LaboratoryReport, LaboratoryResult)
            .join(LaboratoryResult, LaboratoryResult.report_id == LaboratoryReport.id)
            .where(
                LaboratoryReport.user_id == user_id,
                LaboratoryResult.marker.ilike(marker),
            )
            .order_by(LaboratoryReport.report_date.asc().nullsfirst())
        )
        return [(row[0], row[1]) for row in result.all()]


class ImagingRepository(BaseRepository[ImagingReport]):
    model = ImagingReport

    async def list_for_user(self, user_id: uuid.UUID) -> list[ImagingReport]:
        result = await self.session.execute(
            select(ImagingReport)
            .where(ImagingReport.user_id == user_id)
            .options(selectinload(ImagingReport.findings))
            .order_by(ImagingReport.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_for_user(self, report_id: uuid.UUID, user_id: uuid.UUID) -> ImagingReport | None:
        result = await self.session.execute(
            select(ImagingReport)
            .where(ImagingReport.id == report_id, ImagingReport.user_id == user_id)
            .options(selectinload(ImagingReport.findings))
        )
        return result.scalar_one_or_none()
