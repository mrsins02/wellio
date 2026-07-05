"""Health Passport endpoints (FR-006, FR-008).

Purpose: read the passport, patch top-level fields, and drive the conversational
initialization flow.
Permissions: all endpoints require a valid access token and act on the caller's
own passport.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas.common import DataResponse
from app.schemas.health import (
    HealthPassportPublic,
    HealthPassportUpdate,
    InitializeStepRequest,
)
from app.services.health import HealthService

router = APIRouter(prefix="/health", tags=["health-passport"])


@router.get(
    "/passport",
    response_model=DataResponse[HealthPassportPublic],
    summary="Get my health passport",
)
async def get_passport(
    current_user: CurrentUser, session: DbSession
) -> DataResponse[HealthPassportPublic]:
    passport = await HealthService(session).get_or_create_passport(current_user)
    return DataResponse(data=HealthPassportPublic.model_validate(passport))


@router.patch(
    "/passport",
    response_model=DataResponse[HealthPassportPublic],
    summary="Update health passport fields",
)
async def update_passport(
    payload: HealthPassportUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> DataResponse[HealthPassportPublic]:
    passport = await HealthService(session).update_passport(current_user, payload)
    return DataResponse(data=HealthPassportPublic.model_validate(passport))


@router.post(
    "/initialize",
    response_model=DataResponse[HealthPassportPublic],
    summary="Apply one initialization step",
)
async def initialize(
    payload: InitializeStepRequest,
    current_user: CurrentUser,
    session: DbSession,
) -> DataResponse[HealthPassportPublic]:
    passport = await HealthService(session).initialize_step(current_user, payload)
    return DataResponse(data=HealthPassportPublic.model_validate(passport))
