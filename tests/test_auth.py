"""Integration tests for the authentication endpoints."""

from __future__ import annotations

from httpx import AsyncClient

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
REFRESH = "/api/v1/auth/refresh"
LOGOUT = "/api/v1/auth/logout"

VALID = {
    "full_name": "Test User",
    "username": "tester",
    "password": "Str0ng-Passphrase!",
}


async def test_register_returns_public_user(client: AsyncClient) -> None:
    resp = await client.post(REGISTER, json=VALID)
    assert resp.status_code == 201
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["username"] == "tester"
    assert "password" not in body["data"]
    assert "password_hash" not in body["data"]


async def test_register_duplicate_username_conflicts(client: AsyncClient) -> None:
    await client.post(REGISTER, json=VALID)
    resp = await client.post(REGISTER, json=VALID)
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "conflict"


async def test_register_weak_password_rejected(client: AsyncClient) -> None:
    resp = await client.post(REGISTER, json={**VALID, "password": "short"})
    assert resp.status_code == 422


async def test_login_success_returns_tokens(client: AsyncClient) -> None:
    await client.post(REGISTER, json=VALID)
    resp = await client.post(LOGIN, json={"username": "tester", "password": VALID["password"]})
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["token_type"] == "bearer"


async def test_login_wrong_password_rejected(client: AsyncClient) -> None:
    await client.post(REGISTER, json=VALID)
    resp = await client.post(LOGIN, json={"username": "tester", "password": "Wr0ng-Passphrase!"})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "invalid_credentials"


async def test_login_unknown_user_rejected(client: AsyncClient) -> None:
    resp = await client.post(LOGIN, json={"username": "ghost", "password": "Wr0ng-Passphrase!"})
    assert resp.status_code == 401


async def test_refresh_rotates_and_revokes_old_token(client: AsyncClient) -> None:
    await client.post(REGISTER, json=VALID)
    login = await client.post(LOGIN, json={"username": "tester", "password": VALID["password"]})
    old_refresh = login.json()["data"]["refresh_token"]

    rotated = await client.post(REFRESH, json={"refresh_token": old_refresh})
    assert rotated.status_code == 200
    new_refresh = rotated.json()["data"]["refresh_token"]
    assert new_refresh != old_refresh

    # The old token must no longer work (rotation revokes it).
    reused = await client.post(REFRESH, json={"refresh_token": old_refresh})
    assert reused.status_code == 401


async def test_logout_revokes_refresh_token(client: AsyncClient) -> None:
    await client.post(REGISTER, json=VALID)
    login = await client.post(LOGIN, json={"username": "tester", "password": VALID["password"]})
    refresh_token = login.json()["data"]["refresh_token"]

    logout = await client.post(LOGOUT, json={"refresh_token": refresh_token})
    assert logout.status_code == 200

    after = await client.post(REFRESH, json={"refresh_token": refresh_token})
    assert after.status_code == 401


async def test_me_requires_authentication(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


async def test_me_returns_current_user(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    resp = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["username"] == "amin"


async def test_refresh_with_garbage_token_rejected(client: AsyncClient) -> None:
    resp = await client.post(REFRESH, json={"refresh_token": "not-a-real-token"})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "invalid_token"


async def test_logout_is_idempotent_for_unknown_token(client: AsyncClient) -> None:
    resp = await client.post(LOGOUT, json={"refresh_token": "never-issued"})
    assert resp.status_code == 200


async def test_invalid_bearer_token_rejected(client: AsyncClient) -> None:
    resp = await client.get(
        "/api/v1/auth/me", headers={"Authorization": "Bearer garbage.token.value"}
    )
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "invalid_token"


async def test_username_is_case_insensitive(client: AsyncClient) -> None:
    await client.post(REGISTER, json=VALID)
    resp = await client.post(LOGIN, json={"username": "TESTER", "password": VALID["password"]})
    assert resp.status_code == 200
