"""Admin endpoints.

Purpose: user oversight and platform statistics.
Permissions: administrator only (``is_admin``).
"""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.api.deps import CurrentAdmin, DbSession
from app.schemas.common import DataResponse
from app.schemas.user import UserPublic
from app.services.admin import AdminService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=DataResponse[list[UserPublic]], summary="List users")
async def list_users(
    _admin: CurrentAdmin,
    session: DbSession,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> DataResponse[list[UserPublic]]:
    users = await AdminService(session).list_users(limit=limit, offset=offset)
    return DataResponse(data=[UserPublic.model_validate(u) for u in users])


@router.get("/stats", response_model=DataResponse[dict[str, int]], summary="Platform statistics")
async def stats(_admin: CurrentAdmin, session: DbSession) -> DataResponse[dict[str, int]]:
    return DataResponse(data=await AdminService(session).stats())
