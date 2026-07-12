"""Tests for security utilities (password hashing, JWT tokens)."""

from uuid import UUID, uuid4

import jwt
import pytest

from apollo_ai_api.config import get_settings
from apollo_ai_api.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

_INVALID_TOKENS = [
    "",
    "not-a-jwt",
    "header.payload.invalid",
    "eyJhbGciOiJIUzI1NiJ9.notajson.notasig",
]


def test_hash_and_verify_password() -> None:
    password = "MySecurePass123!"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed) is True


def test_verify_wrong_password() -> None:
    hashed = hash_password("RightPass123!")
    assert verify_password("WrongPass456!", hashed) is False


def test_create_and_decode_token() -> None:
    user_id = uuid4()
    token = create_access_token(user_id)

    payload = decode_access_token(token)
    assert UUID(payload["sub"]) == user_id


def test_token_contains_expected_claims() -> None:
    user_id = uuid4()
    token = create_access_token(user_id)

    payload = decode_access_token(token)
    assert payload["sub"] == str(user_id)
    assert "exp" in payload
    assert "iat" in payload


@pytest.mark.parametrize("bad_token", _INVALID_TOKENS)
def test_decode_invalid_token_raises(bad_token: str) -> None:
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(bad_token)


def test_decode_expired_token_raises() -> None:
    """Tokens with a past-expiry should be rejected."""
    settings = get_settings()
    expired_token = jwt.encode(
        {"sub": str(uuid4()), "exp": 0, "iat": 0},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(jwt.PyJWTError):
        decode_access_token(expired_token)
