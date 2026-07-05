"""Authentication endpoints (FR-001, FR-002).

Purpose: register accounts, log in, rotate tokens, log out, and expose the
current identity.
Permissions: register/login/refresh/logout are public; ``/me`` requires a valid
access token.
Errors: ``conflict`` (duplicate username), ``invalid_credentials``,
``invalid_token`` — all returned in the standard error envelope.
"""

from __future__ import annotations

from fastapi import APIRouter, Request, status

from app.api.deps import CurrentUser, DbSession, SettingsDep
from app.schemas.auth import (
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
)
from app.schemas.common import DataResponse, MessageResponse
from app.schemas.user import UserPublic
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=DataResponse[UserPublic],
    status_code=status.HTTP_201_CREATED,
    summary="Register a new account",
)
async def register(
    payload: RegisterRequest,
    session: DbSession,
    settings: SettingsDep,
) -> DataResponse[UserPublic]:
    user = await AuthService(session, settings).register(payload)
    return DataResponse(data=UserPublic.model_validate(user))


@router.post(
    "/login",
    response_model=DataResponse[TokenPair],
    summary="Authenticate and receive an access/refresh token pair",
)
async def login(
    payload: LoginRequest,
    request: Request,
    session: DbSession,
    settings: SettingsDep,
) -> DataResponse[TokenPair]:
    _, tokens = await AuthService(session, settings).login(
        payload,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )
    return DataResponse(data=tokens)


@router.post(
    "/refresh",
    response_model=DataResponse[TokenPair],
    summary="Rotate a refresh token for a new token pair",
)
async def refresh(
    payload: RefreshRequest,
    session: DbSession,
    settings: SettingsDep,
) -> DataResponse[TokenPair]:
    tokens = await AuthService(session, settings).refresh(payload.refresh_token)
    return DataResponse(data=tokens)


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Revoke a refresh session",
)
async def logout(
    payload: LogoutRequest,
    session: DbSession,
    settings: SettingsDep,
) -> MessageResponse:
    await AuthService(session, settings).logout(payload.refresh_token)
    return MessageResponse(message="Logged out.")


@router.get(
    "/me",
    response_model=DataResponse[UserPublic],
    summary="Return the authenticated user",
)
async def me(current_user: CurrentUser) -> DataResponse[UserPublic]:
    return DataResponse(data=UserPublic.model_validate(current_user))
