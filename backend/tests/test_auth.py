from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import AppError
from app.modules.audit.models import AuditLog
from app.modules.auth.dependencies import get_active_user
from app.modules.auth.models import RefreshToken

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"
INVALID = {"error": {"code": "invalid_credentials"}}


def login(
    client: TestClient,
    username: str = "anna",
    password: str = PASSWORD,
):
    return client.post(
        "/auth/login",
        json={"username": username, "password": password},
    )


def bearer(response) -> dict[str, str]:
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def refresh_with(client: TestClient, token: str):
    """Send a refresh token without using any cookie the client holds."""
    client.cookies.clear()
    return client.post(
        "/auth/refresh",
        headers={"Cookie": f"refresh_token={token}"},
    )


def audit_actions(db: Session) -> set[str]:
    return set(db.scalars(select(AuditLog.action)))


def test_login_returns_token_and_sets_refresh_cookie(client, db, make_user):
    user = make_user()

    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == settings.access_token_minutes * 60
    cookie = response.headers["set-cookie"].lower()
    assert "refresh_token=" in cookie
    assert "httponly" in cookie
    assert "path=/auth" in cookie
    db.refresh(user)
    assert user.last_login_at is not None
    assert "auth.login" in audit_actions(db)


def test_username_is_matched_ignoring_case_and_spaces(client, make_user):
    make_user("Anna.Schmidt")
    assert login(client, "  anna.SCHMIDT ").status_code == 200


def test_wrong_password_unknown_user_and_inactive_user_look_identical(client, make_user):
    make_user("anna")
    make_user("gone", is_active=False)

    responses = [
        login(client, "anna", "wrong password here"),
        login(client, "nobody"),
        login(client, "gone"),
    ]

    for response in responses:
        assert response.status_code == 401
        assert response.json() == INVALID


def test_failed_logins_are_counted_and_audited_without_the_password(client, db, make_user):
    user = make_user()

    login(client, password="not the password")

    db.refresh(user)
    assert user.failed_login_attempts == 1
    entries = list(db.scalars(select(AuditLog).where(AuditLog.action == "auth.login_failed")))
    assert entries
    assert all("not the password" not in str(entry.details) for entry in entries)


def test_account_locks_after_repeated_failures_and_unlocks_later(client, db, make_user):
    user = make_user()

    for _ in range(settings.max_failed_logins):
        assert login(client, password="wrong password here").status_code == 401

    locked = login(client)
    assert locked.status_code == 429
    assert locked.json() == {"error": {"code": "account_locked"}}

    db.refresh(user)
    user.locked_until = datetime.now(UTC) - timedelta(seconds=1)
    db.flush()
    assert login(client).status_code == 200
    db.refresh(user)
    assert user.failed_login_attempts == 0
    assert user.locked_until is None


def test_successful_login_resets_the_failure_counter(client, db, make_user):
    user = make_user()
    login(client, password="wrong password here")
    login(client, password="wrong password here")

    assert login(client).status_code == 200

    db.refresh(user)
    assert user.failed_login_attempts == 0


def test_me_requires_a_valid_token(client, make_user):
    make_user()
    assert client.get("/auth/me").status_code == 401
    response = client.get("/auth/me", headers={"Authorization": "Bearer nonsense"})
    assert response.status_code == 401


def test_me_returns_role_and_permissions_but_no_secrets(client, make_user):
    make_user(role_key="restaurant_leader")

    response = client.get("/auth/me", headers=bearer(login(client)))

    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "restaurant_leader"
    assert "assignment:manage" in body["permissions"]
    assert "user:manage" not in body["permissions"]
    assert "password_hash" not in response.text
    assert "argon2" not in response.text


def test_deactivated_user_loses_access_immediately(client, db, make_user):
    user = make_user()
    headers = bearer(login(client))
    assert client.get("/auth/me", headers=headers).status_code == 200

    user.is_active = False
    db.flush()

    assert client.get("/auth/me", headers=headers).status_code == 401


def test_refresh_rotates_the_token_and_old_one_stops_working(client, make_user):
    make_user()
    login(client)
    old_token = client.cookies.get("refresh_token")

    refreshed = client.post("/auth/refresh")
    assert refreshed.status_code == 200
    new_token = client.cookies.get("refresh_token")
    assert new_token != old_token
    assert client.get("/auth/me", headers=bearer(refreshed)).status_code == 200

    assert refresh_with(client, old_token).status_code == 401


def test_reusing_an_old_refresh_token_ends_all_sessions(client, db, make_user):
    make_user()
    login(client)
    old_token = client.cookies.get("refresh_token")
    client.post("/auth/refresh")
    new_token = client.cookies.get("refresh_token")

    assert refresh_with(client, old_token).status_code == 401

    assert refresh_with(client, new_token).status_code == 401
    assert "auth.token_reuse_detected" in audit_actions(db)


def test_refresh_without_cookie_or_with_expired_token_fails(client, db, make_user):
    make_user()
    assert client.post("/auth/refresh").status_code == 401

    login(client)
    db.execute(update(RefreshToken).values(expires_at=datetime.now(UTC) - timedelta(minutes=1)))
    assert client.post("/auth/refresh").status_code == 401


def test_logout_revokes_the_session_and_is_safe_to_repeat(client, make_user):
    make_user()
    login(client)
    token = client.cookies.get("refresh_token")

    assert client.post("/auth/logout").status_code == 204
    assert refresh_with(client, token).status_code == 401
    assert client.post("/auth/logout").status_code == 204


def test_change_password(client, db, make_user):
    make_user()
    response = login(client)
    headers = bearer(response)
    other_session = client.cookies.get("refresh_token")
    new_password = "a brand new password 42"

    wrong = client.post(
        "/auth/change-password",
        headers=headers,
        json={
            "current_password": "wrong password here",
            "new_password": new_password,
        },
    )
    assert wrong.status_code == 400
    assert wrong.json() == {"error": {"code": "wrong_current_password"}}

    short = client.post(
        "/auth/change-password",
        headers=headers,
        json={"current_password": PASSWORD, "new_password": "short"},
    )
    assert short.status_code == 422
    assert short.json() == {"error": {"code": "password_too_short"}}

    changed = client.post(
        "/auth/change-password",
        headers=headers,
        json={"current_password": PASSWORD, "new_password": new_password},
    )
    assert changed.status_code == 200
    assert changed.json()["must_change_password"] is False
    assert "auth.password_changed" in audit_actions(db)

    assert login(client, password=PASSWORD).status_code == 401
    assert login(client, password=new_password).status_code == 200
    assert refresh_with(client, other_session).status_code == 401


def test_temporary_password_blocks_normal_access_until_changed(client, make_user):
    user = make_user("fresh", must_change_password=True)

    assert login(client, "fresh").json()["must_change_password"] is True
    with pytest.raises(AppError) as error:
        get_active_user(user)
    assert error.value.code == "password_change_required"

    user.must_change_password = False
    assert get_active_user(user) is user
