"""Unit tests for security primitives."""

from __future__ import annotations

import uuid

import pytest
from app.core.config import Settings
from app.core.exceptions import TokenError
from app.core.security import (
    create_access_token,
    decode_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)


@pytest.fixture
def settings() -> Settings:
    return Settings(jwt_secret="unit-test-secret-key-1234567890-abcdef")


def test_password_hash_roundtrip() -> None:
    hashed = hash_password("correct horse battery staple")
    assert hashed != "correct horse battery staple"
    assert verify_password("correct horse battery staple", hashed)
    assert not verify_password("wrong password", hashed)


def test_verify_password_rejects_malformed_hash() -> None:
    assert not verify_password("anything", "not-a-real-hash")


def test_access_token_roundtrip(settings: Settings) -> None:
    user_id = uuid.uuid4()
    token, _ = create_access_token(settings, subject=user_id, extra_claims={"is_admin": True})
    claims = decode_access_token(settings, token)
    assert claims["sub"] == str(user_id)
    assert claims["type"] == "access"
    assert claims["is_admin"] is True


def test_decode_rejects_tampered_token(settings: Settings) -> None:
    token, _ = create_access_token(settings, subject=uuid.uuid4())
    with pytest.raises(TokenError):
        decode_access_token(settings, token + "tampered")


def test_refresh_token_hash_is_deterministic() -> None:
    token = generate_refresh_token()
    assert hash_refresh_token(token) == hash_refresh_token(token)
    assert hash_refresh_token(token) != hash_refresh_token(generate_refresh_token())
