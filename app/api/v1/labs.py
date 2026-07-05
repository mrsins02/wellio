"""Laboratory endpoints (FR-017, FR-019).

Purpose: list laboratory reports, view a report's results, and get a marker
trend timeline. Permissions: authenticated; own data only.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Query

from app.api.deps import CurrentUser, DbSession
from app.schemas.common import DataResponse
from app.schemas.upload import LabReportPublic, LabTimeline
from app.services.lab import LabService

router = APIRouter(prefix="/labs", tags=["labs"])


@router.get("", response_model=DataResponse[list[LabReportPublic]], summary="List lab reports")
async def list_labs(
    current_user: CurrentUser, session: DbSession
) -> DataResponse[list[LabReportPublic]]:
    reports = await LabService(session).list_for_user(current_user.id)
    return DataResponse(data=[LabReportPublic.model_validate(r) for r in reports])


@router.get("/timeline", response_model=DataResponse[LabTimeline], summary="Marker trend timeline")
async def lab_timeline(
    current_user: CurrentUser,
    session: DbSession,
    marker: str = Query(min_length=1, max_length=120),
) -> DataResponse[LabTimeline]:
    timeline = await LabService(session).timeline(current_user.id, marker)
    return DataResponse(data=timeline)


@router.get(
    "/{report_id}", response_model=DataResponse[LabReportPublic], summary="Get a lab report"
)
async def get_lab(
    report_id: uuid.UUID, current_user: CurrentUser, session: DbSession
) -> DataResponse[LabReportPublic]:
    report = await LabService(session).get(report_id, current_user.id)
    return DataResponse(data=LabReportPublic.model_validate(report))
