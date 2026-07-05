"""Dashboard endpoints (FR-020).

Purpose: the aggregated dashboard payload, the medical timeline, and lab-marker
chart series. Permissions: authenticated; own data only.
"""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.api.deps import CurrentUser, DbSession
from app.schemas.common import DataResponse
from app.schemas.dashboard import ChartSeries, DashboardResponse, TimelineItem
from app.services.dashboard import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DataResponse[DashboardResponse], summary="Get the dashboard")
async def get_dashboard(
    current_user: CurrentUser, session: DbSession
) -> DataResponse[DashboardResponse]:
    data = await DashboardService(session).get_dashboard(current_user)
    return DataResponse(data=data)


@router.get(
    "/timeline",
    response_model=DataResponse[list[TimelineItem]],
    summary="Get the medical timeline",
)
async def timeline(
    current_user: CurrentUser, session: DbSession
) -> DataResponse[list[TimelineItem]]:
    items = await DashboardService(session).timeline(current_user)
    return DataResponse(data=items)


@router.get(
    "/charts",
    response_model=DataResponse[ChartSeries],
    summary="Get a lab-marker chart series",
)
async def charts(
    current_user: CurrentUser,
    session: DbSession,
    marker: str = Query(min_length=1, max_length=120),
) -> DataResponse[ChartSeries]:
    series = await DashboardService(session).chart(current_user, marker)
    return DataResponse(data=series)
