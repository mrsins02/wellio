"""Upload endpoints (FR-009).

Purpose: upload original medical files and manage them. The pipeline stores the
original, extracts text, classifies the document, and parses lab/imaging
structure.
Permissions: all endpoints require a valid access token; users only see their
own uploads.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, File, UploadFile, status

from app.api.deps import CurrentUser, DbSession, SettingsDep
from app.schemas.common import DataResponse, MessageResponse
from app.schemas.upload import UploadPublic
from app.services.upload import UploadService

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post(
    "",
    response_model=DataResponse[UploadPublic],
    status_code=status.HTTP_201_CREATED,
    summary="Upload a medical file",
)
async def create_upload(
    current_user: CurrentUser,
    session: DbSession,
    settings: SettingsDep,
    file: UploadFile = File(...),
) -> DataResponse[UploadPublic]:
    data = await file.read()
    upload = await UploadService(session, settings).create(
        current_user.id,
        filename=file.filename or "upload",
        mime_type=file.content_type or "application/octet-stream",
        data=data,
    )
    return DataResponse(data=UploadPublic.model_validate(upload))


@router.get("", response_model=DataResponse[list[UploadPublic]], summary="List my uploads")
async def list_uploads(
    current_user: CurrentUser, session: DbSession, settings: SettingsDep
) -> DataResponse[list[UploadPublic]]:
    uploads = await UploadService(session, settings).list_for_user(current_user.id)
    return DataResponse(data=[UploadPublic.model_validate(u) for u in uploads])


@router.get("/{upload_id}", response_model=DataResponse[UploadPublic], summary="Get an upload")
async def get_upload(
    upload_id: uuid.UUID,
    current_user: CurrentUser,
    session: DbSession,
    settings: SettingsDep,
) -> DataResponse[UploadPublic]:
    upload = await UploadService(session, settings).get(upload_id, current_user.id)
    return DataResponse(data=UploadPublic.model_validate(upload))


@router.delete("/{upload_id}", response_model=MessageResponse, summary="Delete an upload")
async def delete_upload(
    upload_id: uuid.UUID,
    current_user: CurrentUser,
    session: DbSession,
    settings: SettingsDep,
) -> MessageResponse:
    await UploadService(session, settings).delete(upload_id, current_user.id)
    return MessageResponse(message="Upload deleted.")
