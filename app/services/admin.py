"""Administrative service: user oversight and platform stats."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.conversation import Conversation
from app.database.models.upload import Upload
from app.database.models.user import User


class AdminService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_users(self, *, limit: int = 50, offset: int = 0) -> list[User]:
        result = await self._session.execute(
            select(User).order_by(User.created_at.desc()).limit(limit).offset(offset)
        )
        return list(result.scalars().all())

    async def stats(self) -> dict[str, int]:
        async def _count(model: type) -> int:
            result = await self._session.execute(select(func.count()).select_from(model))
            return int(result.scalar_one())

        return {
            "users": await _count(User),
            "conversations": await _count(Conversation),
            "uploads": await _count(Upload),
        }
