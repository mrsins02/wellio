"""Imaging endpoints (FR-018).

Purpose: list and view imaging reports and their findings.
Permissions: authenticated; own data only.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas.common import DataResponse
from app.schemas.upload import ImagingReportPublic
from app.services.imaging import ImagingService

router = APIRouter(prefix="/imaging", tags=["imaging"])


@router.get(
    "", response_model=DataResponse[list[ImagingReportPublic]], summary="List imaging reports"
)
async def list_imaging(
    current_user: CurrentUser, session: DbSession
) -> DataResponse[list[ImagingReportPublic]]:
    reports = await ImagingService(session).list_for_user(current_user.id)
    return DataResponse(data=[ImagingReportPublic.model_validate(r) for r in reports])


@router.get(
    "/{report_id}",
    response_model=DataResponse[ImagingReportPublic],
    summary="Get an imaging report",
)
async def get_imaging(
    report_id: uuid.UUID, current_user: CurrentUser, session: DbSession
) -> DataResponse[ImagingReportPublic]:
    report = await ImagingService(session).get(report_id, current_user.id)
    return DataResponse(data=ImagingReportPublic.model_validate(report))
