"""Symptom endpoints.

Purpose: record and manage reported symptoms (feeds the timeline and doctor
summary). Permissions: authenticated; own data only.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DbSession
from app.schemas.clinical import SymptomCreate, SymptomPublic
from app.schemas.common import DataResponse, MessageResponse
from app.services.symptom import SymptomService

router = APIRouter(prefix="/symptoms", tags=["symptoms"])


@router.get("", response_model=DataResponse[list[SymptomPublic]], summary="List my symptoms")
async def list_symptoms(
    current_user: CurrentUser, session: DbSession
) -> DataResponse[list[SymptomPublic]]:
    symptoms = await SymptomService(session).list_for_user(current_user.id)
    return DataResponse(data=[SymptomPublic.model_validate(s) for s in symptoms])


@router.post(
    "",
    response_model=DataResponse[SymptomPublic],
    status_code=status.HTTP_201_CREATED,
    summary="Record a symptom",
)
async def create_symptom(
    payload: SymptomCreate, current_user: CurrentUser, session: DbSession
) -> DataResponse[SymptomPublic]:
    symptom = await SymptomService(session).create(current_user.id, payload)
    return DataResponse(data=SymptomPublic.model_validate(symptom))


@router.delete("/{symptom_id}", response_model=MessageResponse, summary="Delete a symptom")
async def delete_symptom(
    symptom_id: uuid.UUID, current_user: CurrentUser, session: DbSession
) -> MessageResponse:
    await SymptomService(session).delete(symptom_id, current_user.id)
    return MessageResponse(message="Symptom deleted.")
