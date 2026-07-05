"""Shared pytest fixtures.

Tests run against an in-memory SQLite database (portable, no external services)
and a fake Redis. The application's database and settings dependencies are
overridden so the real Postgres/Redis engines are never initialised.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from app.api import deps
from app.core.config import Environment, Settings
from app.database.base import Base
from app.main import create_app
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    return Settings(
        env=Environment.DEVELOPMENT,
        debug=True,
        jwt_secret="test-secret-key-for-unit-tests-only",
        access_token_expire_minutes=15,
        refresh_token_expire_days=30,
        rate_limit_enabled=False,
        cors_origins=[],
    )


class _FakeRedis:
    """Minimal async Redis stand-in for readiness checks."""

    async def ping(self) -> bool:
        return True

    async def aclose(self) -> None:
        return None


@pytest_asyncio.fixture
async def client(test_settings: Settings) -> AsyncIterator[AsyncClient]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    sessionmaker = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)

    async def override_db_session() -> AsyncIterator[AsyncSession]:
        async with sessionmaker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app = create_app(settings=test_settings)
    app.state.redis = _FakeRedis()
    app.dependency_overrides[deps.get_app_settings] = lambda: test_settings
    app.dependency_overrides[deps.get_db_session] = override_db_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client

    await engine.dispose()


@pytest_asyncio.fixture
async def registered_user(client: AsyncClient) -> dict[str, str]:
    """Register a user and return credentials plus a valid token pair."""
    credentials = {
        "full_name": "Amin Dehghan",
        "username": "amin",
        "password": "Str0ng-Passphrase!",
    }
    await client.post("/api/v1/auth/register", json=credentials)
    login = await client.post(
        "/api/v1/auth/login",
        json={"username": credentials["username"], "password": credentials["password"]},
    )
    tokens = login.json()["data"]
    return {**credentials, **tokens}


@pytest.fixture
def auth_headers(registered_user: dict[str, str]) -> dict[str, str]:
    return {"Authorization": f"Bearer {registered_user['access_token']}"}
