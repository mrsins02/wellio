"""Redis-backed fixed-window rate limiter.

Used by the API middleware to throttle abusive clients. Fails open (allows the
request) if Redis is unavailable so a cache outage never takes down the API,
while logging the degradation.
"""

from __future__ import annotations

from dataclasses import dataclass

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True, slots=True)
class RateLimitResult:
    allowed: bool
    limit: int
    remaining: int
    retry_after_seconds: int


class RateLimiter:
    """Fixed-window counter keyed by client identity."""

    def __init__(self, redis: Redis, *, limit: int, window_seconds: int) -> None:
        self._redis = redis
        self._limit = limit
        self._window = window_seconds

    async def check(self, identity: str) -> RateLimitResult:
        """Increment and evaluate the counter for ``identity``."""
        key = f"ratelimit:{identity}"
        try:
            async with self._redis.pipeline(transaction=True) as pipe:
                pipe.incr(key)
                pipe.expire(key, self._window, nx=True)
                count, _ = await pipe.execute()
        except RedisError:
            logger.warning("rate_limit_unavailable", identity=identity)
            return RateLimitResult(True, self._limit, self._limit, 0)

        remaining = max(0, self._limit - int(count))
        allowed = int(count) <= self._limit
        return RateLimitResult(
            allowed=allowed,
            limit=self._limit,
            remaining=remaining,
            retry_after_seconds=self._window if not allowed else 0,
        )
