"""Integration tests for the Health Passport endpoints and system probes."""

from __future__ import annotations

from httpx import AsyncClient

PASSPORT = "/api/v1/health/passport"
INITIALIZE = "/api/v1/health/initialize"


async def test_passport_created_empty_on_first_access(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resp = await client.get(PASSPORT, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["completed"] is False
    assert data["biological_sex"] == "unknown"
    assert data["allergies"] == []


async def test_update_passport_recomputes_bmi(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    resp = await client.patch(
        PASSPORT,
        headers=auth_headers,
        json={"height_cm": 180, "weight_kg": 81, "biological_sex": "male"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    # 81 / 1.8^2 = 25.0
    assert data["bmi"] == 25.0
    assert data["biological_sex"] == "male"


async def test_initialize_step_marks_completed(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    step = await client.post(
        INITIALIZE,
        headers=auth_headers,
        json={"updates": {"age": 34, "smoking": "never"}, "complete": True},
    )
    assert step.status_code == 200
    data = step.json()["data"]
    assert data["age"] == 34
    assert data["smoking"] == "never"
    assert data["completed"] is True


async def test_initialize_partial_step_does_not_overwrite(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    await client.post(
        INITIALIZE, headers=auth_headers, json={"updates": {"age": 34}, "complete": False}
    )
    # A later step that omits age must not clear it (FR-007 refusal handling).
    resp = await client.post(
        INITIALIZE, headers=auth_headers, json={"updates": {"diet": "balanced"}}
    )
    data = resp.json()["data"]
    assert data["age"] == 34
    assert data["diet"] == "balanced"
    assert data["completed"] is False


async def test_passport_requires_auth(client: AsyncClient) -> None:
    resp = await client.get(PASSPORT)
    assert resp.status_code == 401


async def test_liveness_probe(client: AsyncClient) -> None:
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
