"""User profile and settings schemas."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import Field

from app.core.constants import Language, UnitSystem
from app.schemas.common import SchemaBase


class UserPublic(SchemaBase):
    """Safe user representation (never includes the password hash)."""

    id: uuid.UUID
    full_name: str
    username: str
    language: Language
    country_code: str | None
    is_active: bool
    is_admin: bool
    last_login_at: datetime | None
    created_at: datetime


class UserUpdate(SchemaBase):
    """Editable profile fields. All optional (partial update)."""

    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    language: Language | None = None
    country_code: str | None = Field(default=None, max_length=5)


class UserSettingsPublic(SchemaBase):
    timezone: str
    units: UnitSystem
    dark_mode: bool
    notification_settings: dict[str, Any]
    ai_preferences: dict[str, Any]


class UserSettingsUpdate(SchemaBase):
    timezone: str | None = Field(default=None, max_length=64)
    units: UnitSystem | None = None
    dark_mode: bool | None = None
    notification_settings: dict[str, Any] | None = None
    ai_preferences: dict[str, Any] | None = None
