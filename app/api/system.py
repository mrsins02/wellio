"""Liveness and readiness probes (deployment spec: /health, /ready).

``/health`` is a cheap liveness signal. ``/ready`` verifies dependencies
(database, Redis) so orchestrators only route traffic to instances that can
actually serve requests.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request, Response, status
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app import __version__
from app.core.logging import get_logger
from app.database.session import get_sessionmaker

logger = get_logger(__name__)

router = APIRouter(tags=["system"])


@router.get("/health", summary="Liveness probe")
async def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@router.get("/ready", summary="Readiness probe")
async def ready(request: Request, response: Response) -> dict[str, Any]:
    checks: dict[str, str] = {}

    try:
        async with get_sessionmaker()() as session:
            await session.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except (SQLAlchemyError, RuntimeError) as exc:
        checks["database"] = "error"
        logger.warning("readiness_db_failed", error=str(exc))

    try:
        await request.app.state.redis.ping()
        checks["redis"] = "ok"
    except (RedisError, AttributeError) as exc:
        checks["redis"] = "error"
        logger.warning("readiness_redis_failed", error=str(exc))

    ready_ok = all(value == "ok" for value in checks.values())
    if not ready_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"status": "ready" if ready_ok else "degraded", "checks": checks}
