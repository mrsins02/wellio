"""Shared schema building blocks and the standard response envelope."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class SchemaBase(BaseModel):
    """Base for all schemas. Strict: unknown fields are rejected (extra=forbid)."""

    model_config = ConfigDict(extra="forbid", from_attributes=True)


class ErrorDetail(BaseModel):
    code: str = Field(examples=["not_found"])
    message: str = Field(examples=["The requested resource does not exist."])
    details: dict[str, Any] = Field(default_factory=dict)


class ErrorResponse(BaseModel):
    """Standard error envelope returned for every non-2xx response."""

    success: bool = False
    error: ErrorDetail


class DataResponse(BaseModel, Generic[T]):
    """Standard success envelope wrapping a typed payload."""

    success: bool = True
    data: T


class MessageResponse(BaseModel):
    """Simple acknowledgement envelope for actions without a payload."""

    success: bool = True
    message: str
