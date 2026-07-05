"""Doctor endpoints (FR-021, FR-022).

Purpose: generate a physician summary, review diagnosis history, and import a
doctor's prescription (which creates medication reminders and flags allergy
conflicts). Permissions: authenticated; own data only.
"""

from __future__ import annotations

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DbSession
from app.schemas.clinical import (
    DiagnosisPublic,
    PhysicianReportPublic,
    PrescriptionCreate,
)
from app.schemas.common import DataResponse
from app.services.doctor import DoctorService

router = APIRouter(prefix="/doctor", tags=["doctor"])


@router.get(
    "/report",
    response_model=DataResponse[PhysicianReportPublic],
    summary="Generate a physician summary",
)
async def generate_report(
    current_user: CurrentUser, session: DbSession
) -> DataResponse[PhysicianReportPublic]:
    report = await DoctorService(session).generate_report(current_user)
    return DataResponse(data=PhysicianReportPublic.model_validate(report))


@router.get(
    "/history",
    response_model=DataResponse[list[DiagnosisPublic]],
    summary="List diagnoses and prescriptions",
)
async def history(
    current_user: CurrentUser, session: DbSession
) -> DataResponse[list[DiagnosisPublic]]:
    diagnoses = await DoctorService(session).history(current_user)
    return DataResponse(data=[DiagnosisPublic.model_validate(d) for d in diagnoses])


@router.post(
    "/prescription",
    response_model=DataResponse[DiagnosisPublic],
    status_code=status.HTTP_201_CREATED,
    summary="Import a prescription",
)
async def add_prescription(
    payload: PrescriptionCreate, current_user: CurrentUser, session: DbSession
) -> DataResponse[DiagnosisPublic]:
    diagnosis = await DoctorService(session).add_prescription(current_user, payload)
    return DataResponse(data=DiagnosisPublic.model_validate(diagnosis))
