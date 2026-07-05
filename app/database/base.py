"""Declarative base and shared mixins for all ORM models.

Every table carries a UUID primary key and audit timestamps. Soft-deletable
tables additionally carry ``deleted_at`` (see :class:`SoftDeleteMixin`). A
consistent naming convention is applied to constraints so Alembic autogenerate
produces stable, human-readable migration names.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import JSON, DateTime, Dialect, MetaData, String, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

#: Portable UUID column type: native ``uuid`` on PostgreSQL, ``CHAR(32)`` on
#: SQLite (used by the test suite). ``as_uuid=True`` keeps Python-side values as
#: :class:`uuid.UUID`.
GUID = Uuid(as_uuid=True)

#: Portable JSON column: ``JSONB`` on PostgreSQL, generic ``JSON`` elsewhere.
JSONColumn = JSON().with_variant(JSONB(), "postgresql")


class StrEnumType(TypeDecorator[StrEnum]):
    """Store a :class:`~enum.StrEnum` as ``VARCHAR`` and coerce it back on read.

    Renders identical DDL to ``String(length)`` (so it needs no migration
    change) while guaranteeing the ORM returns real enum members — keeping
    ``.value`` access and ``is`` identity comparisons correct in service code.
    """

    impl = String
    cache_ok = True

    def __init__(self, enum_cls: type[StrEnum], length: int = 32) -> None:
        self._enum_cls = enum_cls
        super().__init__(length=length)

    def process_bind_param(self, value: Any, dialect: Dialect) -> str | None:
        if value is None:
            return None
        return value.value if isinstance(value, self._enum_cls) else str(value)

    def process_result_value(self, value: Any, dialect: Dialect) -> StrEnum | None:
        if value is None:
            return None
        return self._enum_cls(value)


NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base with a shared metadata naming convention."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class UUIDPrimaryKeyMixin:
    """Adds a UUID v4 primary key generated application-side."""

    id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        primary_key=True,
        default=uuid.uuid4,
    )


class TimestampMixin:
    """Adds ``created_at`` / ``updated_at`` audit timestamps (UTC)."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class SoftDeleteMixin:
    """Adds a nullable ``deleted_at`` marker for logical deletion."""

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
    )


class BaseModel(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Convenience base: UUID PK + timestamps. Abstract."""

    __abstract__ = True
