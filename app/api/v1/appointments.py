"""Appointment endpoints (FR-023).

Purpose: list medical specialties and search for physicians via the configured
directory provider. Permissions: authenticated.
"""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.api.deps import CurrentUser, DbSession
from app.schemas.clinical import AppointmentSearchResponse
from app.schemas.common import DataResponse
from app.services.appointment import AppointmentService

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.get(
    "/specialties",
    response_model=DataResponse[list[str]],
    summary="List medical specialties",
)
async def specialties(current_user: CurrentUser, session: DbSession) -> DataResponse[list[str]]:
    return DataResponse(data=AppointmentService(session).specialties())


@router.get(
    "/search",
    response_model=DataResponse[AppointmentSearchResponse],
    summary="Search physicians",
)
async def search(
    current_user: CurrentUser,
    session: DbSession,
    specialty: str = Query(min_length=1, max_length=120),
    city: str | None = Query(default=None, max_length=120),
) -> DataResponse[AppointmentSearchResponse]:
    result = await AppointmentService(session).search(specialty=specialty, city=city)
    return DataResponse(data=result)
