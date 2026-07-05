"""User profile and settings endpoints.

Purpose: read/update the profile, manage preferences, and delete the account.
Permissions: all endpoints require a valid access token; a user may only act on
their own record.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas.common import DataResponse, MessageResponse
from app.schemas.user import (
    UserPublic,
    UserSettingsPublic,
    UserSettingsUpdate,
    UserUpdate,
)
from app.services.user import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=DataResponse[UserPublic], summary="Get my profile")
async def get_me(current_user: CurrentUser) -> DataResponse[UserPublic]:
    return DataResponse(data=UserPublic.model_validate(current_user))


@router.patch("/me", response_model=DataResponse[UserPublic], summary="Update my profile")
async def update_me(
    payload: UserUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> DataResponse[UserPublic]:
    user = await UserService(session).update_profile(current_user, payload)
    return DataResponse(data=UserPublic.model_validate(user))


@router.delete("/me", response_model=MessageResponse, summary="Delete my account")
async def delete_me(current_user: CurrentUser, session: DbSession) -> MessageResponse:
    await UserService(session).delete_account(current_user)
    return MessageResponse(message="Account scheduled for deletion.")


@router.get(
    "/settings",
    response_model=DataResponse[UserSettingsPublic],
    summary="Get my settings",
)
async def get_settings(
    current_user: CurrentUser, session: DbSession
) -> DataResponse[UserSettingsPublic]:
    settings = await UserService(session).get_or_create_settings(current_user)
    return DataResponse(data=UserSettingsPublic.model_validate(settings))


@router.patch(
    "/settings",
    response_model=DataResponse[UserSettingsPublic],
    summary="Update my settings",
)
async def update_settings(
    payload: UserSettingsUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> DataResponse[UserSettingsPublic]:
    settings = await UserService(session).update_settings(current_user, payload)
    return DataResponse(data=UserSettingsPublic.model_validate(settings))
