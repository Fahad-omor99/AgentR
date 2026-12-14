import uuid
from datetime import UTC, datetime, timedelta

import jwt

from app.core.config import settings
from app.core.security import (
    ALGORITHM,
    create_access_token,
    decode_access_token,
    hash_password,
    hash_refresh_token,
    new_refresh_token,
    verify_password,
)


def test_password_hash_verifies_and_is_not_the_password():
    hashed = hash_password("a long enough password")
    assert hashed != "a long enough password"
    assert hashed.startswith("$argon2")
    assert verify_password("a long enough password", hashed)
    assert not verify_password("another password", hashed)


def test_same_password_gets_different_hashes():
    first_hash = hash_password("same password here")
    second_hash = hash_password("same password here")
    assert first_hash != second_hash


def test_verify_password_rejects_garbage_hash():
    assert not verify_password("anything", "not-a-hash")


def test_access_token_round_trip():
    user_id = uuid.uuid4()
    assert decode_access_token(create_access_token(user_id)) == user_id


def _token(**claims) -> str:
    payload = {"sub": str(uuid.uuid4()), "type": "access", **claims}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def test_expired_access_token_is_rejected():
    expired = datetime.now(UTC) - timedelta(minutes=1)
    assert decode_access_token(_token(exp=expired)) is None


def test_token_signed_with_another_key_is_rejected():
    exp = datetime.now(UTC) + timedelta(minutes=5)
    forged = jwt.encode(
        {"sub": str(uuid.uuid4()), "type": "access", "exp": exp},
        "x" * 40,
        algorithm=ALGORITHM,
    )
    assert decode_access_token(forged) is None


def test_token_without_access_type_is_rejected():
    exp = datetime.now(UTC) + timedelta(minutes=5)
    assert decode_access_token(_token(exp=exp, type="refresh")) is None


def test_garbage_is_rejected():
    assert decode_access_token("not.a.token") is None


def test_refresh_tokens_are_random_and_hashed_consistently():
    first, second = new_refresh_token(), new_refresh_token()
    assert first != second
    assert hash_refresh_token(first) == hash_refresh_token(first)
    assert hash_refresh_token(first) != first
