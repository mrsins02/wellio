"""Authentication request/response schemas."""

from __future__ import annotations

from pydantic import Field, field_validator

from app.core.constants import (
    PASSWORD_MAX_LENGTH,
    PASSWORD_MIN_LENGTH,
    USERNAME_MAX_LENGTH,
    USERNAME_MIN_LENGTH,
    USERNAME_PATTERN,
)
from app.schemas.common import SchemaBase


class RegisterRequest(SchemaBase):
    """FR-001 registration payload."""

    full_name: str = Field(min_length=1, max_length=120, examples=["Amin Dehghan"])
    username: str = Field(
        min_length=USERNAME_MIN_LENGTH,
        max_length=USERNAME_MAX_LENGTH,
        pattern=USERNAME_PATTERN,
        examples=["amin"],
    )
    password: str = Field(
        min_length=PASSWORD_MIN_LENGTH,
        max_length=PASSWORD_MAX_LENGTH,
        examples=["a-strong-passphrase"],
    )

    @field_validator("username")
    @classmethod
    def normalise_username(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("password")
    @classmethod
    def password_complexity(cls, value: str) -> str:
        if value.isalpha() or value.isdigit():
            raise ValueError("Password must contain a mix of letters and other characters.")
        return value


class LoginRequest(SchemaBase):
    """FR-002 login payload."""

    username: str = Field(examples=["amin"])
    password: str = Field(examples=["a-strong-passphrase"])

    @field_validator("username")
    @classmethod
    def normalise_username(cls, value: str) -> str:
        return value.strip().lower()


class RefreshRequest(SchemaBase):
    refresh_token: str


class LogoutRequest(SchemaBase):
    refresh_token: str


class TokenPair(SchemaBase):
    """Issued on login/refresh."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"  # noqa: S105 - OAuth token type label, not a secret
    expires_in: int = Field(description="Access token lifetime in seconds.")
