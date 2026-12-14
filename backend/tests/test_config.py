import pytest
from pydantic import ValidationError

from app.core.config import Settings

DATABASE = {"postgres_user": "u", "postgres_password": "p", "postgres_db": "d"}


def settings_with(**values) -> Settings:
    return Settings(_env_file=None, **DATABASE, **values)


def test_a_long_random_secret_key_is_accepted():
    assert settings_with(secret_key="k" * 40).secret_key == "k" * 40


@pytest.mark.parametrize("secret", ["too-short", "change-me-" + "x" * 40])
def test_weak_or_placeholder_secret_keys_are_rejected(secret):
    with pytest.raises(ValidationError):
        settings_with(secret_key=secret)


def test_demo_password_must_be_long_enough():
    with pytest.raises(ValidationError):
        settings_with(secret_key="k" * 40, demo_user_password="short")
