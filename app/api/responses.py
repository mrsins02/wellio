"""Helpers for building the standard response envelope."""

from __future__ import annotations

from typing import Any

from app.core.exceptions import WellioError
from app.schemas.common import ErrorDetail, ErrorResponse


def error_payload(error: WellioError) -> dict[str, Any]:
    """Serialise a domain error into the standard envelope."""
    return ErrorResponse(
        error=ErrorDetail(
            code=error.code,
            message=error.message,
            details=error.details,
        )
    ).model_dump()


def error_payload_raw(
    code: str, message: str, details: dict[str, Any] | None = None
) -> dict[str, Any]:
    return ErrorResponse(
        error=ErrorDetail(code=code, message=message, details=details or {})
    ).model_dump()
