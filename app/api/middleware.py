"""HTTP middleware: request context/logging and rate limiting."""

from __future__ import annotations

import time
import uuid
from collections.abc import Awaitable, Callable

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.api.responses import error_payload_raw
from app.core.config import Settings
from app.core.logging import get_logger
from app.core.rate_limit import RateLimiter

logger = get_logger(__name__)

RequestHandler = Callable[[Request], Awaitable[Response]]


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Assign a request id, bind logging context, and log completion + latency."""

    async def dispatch(self, request: Request, call_next: RequestHandler) -> Response:
        request_id = request.headers.get("x-request-id") or uuid.uuid4().hex
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )
        request.state.request_id = request_id
        start = time.perf_counter()
        try:
            response = await call_next(request)
        finally:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            structlog.contextvars.bind_contextvars(latency_ms=elapsed_ms)
        response.headers["x-request-id"] = request_id
        logger.info("request_completed", status_code=response.status_code)
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Fixed-window rate limiting keyed by client IP (before auth)."""

    def __init__(self, app: object, settings: Settings) -> None:
        super().__init__(app)  # type: ignore[arg-type]
        self._settings = settings

    async def dispatch(self, request: Request, call_next: RequestHandler) -> Response:
        if not self._settings.rate_limit_enabled or request.url.path in _EXEMPT_PATHS:
            return await call_next(request)

        limiter: RateLimiter = request.app.state.rate_limiter
        identity = _client_identity(request)
        result = await limiter.check(identity)
        if not result.allowed:
            logger.warning("rate_limited", identity=identity)
            response: Response = JSONResponse(
                status_code=429,
                content=error_payload_raw("rate_limited", "Too many requests."),
            )
            response.headers["Retry-After"] = str(result.retry_after_seconds)
        else:
            response = await call_next(request)

        response.headers["X-RateLimit-Limit"] = str(result.limit)
        response.headers["X-RateLimit-Remaining"] = str(result.remaining)
        return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach conservative security headers to every response."""

    async def dispatch(self, request: Request, call_next: RequestHandler) -> Response:
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault(
            "Strict-Transport-Security", "max-age=63072000; includeSubDomains"
        )
        return response


_EXEMPT_PATHS = {"/health", "/ready", "/metrics"}


def _client_identity(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
