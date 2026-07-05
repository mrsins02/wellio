"""Integration tests for user profile and settings endpoints."""

from __future__ import annotations

from httpx import AsyncClient


async def test_get_profile(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    resp = await client.get("/api/v1/users/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["full_name"] == "Amin Dehghan"


async def test_update_profile(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    resp = await client.patch(
        "/api/v1/users/me",
        headers=auth_headers,
        json={"full_name": "Amin D.", "language": "fa", "country_code": "IR"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["full_name"] == "Amin D."
    assert data["language"] == "fa"
    assert data["country_code"] == "IR"


async def test_settings_defaults_created_on_access(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resp = await client.get("/api/v1/users/settings", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["timezone"] == "UTC"
    assert data["units"] == "metric"
    assert data["dark_mode"] is True


async def test_update_settings(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    resp = await client.patch(
        "/api/v1/users/settings",
        headers=auth_headers,
        json={"timezone": "Asia/Tehran", "units": "imperial", "dark_mode": False},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["timezone"] == "Asia/Tehran"
    assert data["units"] == "imperial"
    assert data["dark_mode"] is False


async def test_delete_account_blocks_further_access(
    client: AsyncClient, registered_user: dict[str, str], auth_headers: dict[str, str]
) -> None:
    deleted = await client.delete("/api/v1/users/me", headers=auth_headers)
    assert deleted.status_code == 200

    # Login must now fail because the account is deactivated.
    relogin = await client.post(
        "/api/v1/auth/login",
        json={"username": registered_user["username"], "password": registered_user["password"]},
    )
    assert relogin.status_code == 401


async def test_unknown_field_is_rejected(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    resp = await client.patch("/api/v1/users/me", headers=auth_headers, json={"is_admin": True})
    assert resp.status_code == 422
