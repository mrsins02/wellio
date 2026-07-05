"""User, settings, and session (refresh-token) models."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import Language, UnitSystem
from app.database.base import GUID, BaseModel, JSONColumn, SoftDeleteMixin, StrEnumType

if TYPE_CHECKING:
    from app.database.models.health import HealthPassport


class User(BaseModel, SoftDeleteMixin):
    """Authentication and identity for a Wellio account."""

    __tablename__ = "users"

    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    username: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[Language] = mapped_column(
        StrEnumType(Language, 5), default=Language.ENGLISH, nullable=False
    )
    country_code: Mapped[str | None] = mapped_column(String(5), nullable=True, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    settings: Mapped[UserSettings | None] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    sessions: Mapped[list[Session]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    passport: Mapped[HealthPassport | None] = relationship(  # noqa: F821
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )


class UserSettings(BaseModel):
    """Per-user preferences (timezone, units, notifications, AI options)."""

    __tablename__ = "user_settings"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    timezone: Mapped[str] = mapped_column(String(64), default="UTC", nullable=False)
    units: Mapped[UnitSystem] = mapped_column(
        StrEnumType(UnitSystem, 10), default=UnitSystem.METRIC, nullable=False
    )
    dark_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notification_settings: Mapped[dict[str, Any]] = mapped_column(
        JSONColumn, default=dict, nullable=False
    )
    ai_preferences: Mapped[dict[str, Any]] = mapped_column(JSONColumn, default=dict, nullable=False)

    user: Mapped[User] = relationship(back_populates="settings")


class Session(BaseModel):
    """A refresh-token session. Stores only the token hash so it is revocable."""

    __tablename__ = "sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    refresh_token_hash: Mapped[str] = mapped_column(
        String(64), nullable=False, unique=True, index=True
    )
    user_agent: Mapped[str | None] = mapped_column(String(256), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user: Mapped[User] = relationship(back_populates="sessions")
