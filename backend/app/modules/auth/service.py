import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import AppError
from app.core.security import (
    create_access_token,
    hash_password,
    hash_refresh_token,
    new_refresh_token,
    verify_dummy_password,
    verify_password,
)
from app.modules.audit import service as audit
from app.modules.auth.models import RefreshToken, User

MIN_PASSWORD_LENGTH = 12


def _now() -> datetime:
    return datetime.now(UTC)


def validate_new_password(password: str, username: str) -> None:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise AppError(422, "password_too_short")
    if password.lower() == username.lower():
        raise AppError(422, "password_same_as_username")


def authenticate(
    db: Session,
    username: str,
    password: str,
    ip: str | None,
) -> User:
    now = _now()
    user = db.scalars(
        select(User).where(func.lower(User.username) == username.strip().lower())
    ).one_or_none()

    if user is None or not user.is_active:
        verify_dummy_password(password)
        audit.record(
            db,
            "auth.login_failed",
            ip_address=ip,
            details={"reason": "unknown_user"},
        )
        db.commit()
        raise AppError(401, "invalid_credentials")

    if user.locked_until is not None and user.locked_until > now:
        audit.record(db, "auth.login_blocked", actor_id=user.id, ip_address=ip)
        db.commit()
        raise AppError(429, "account_locked")

    if not verify_password(password, user.password_hash):
        user.failed_login_attempts += 1
        audit.record(db, "auth.login_failed", actor_id=user.id, ip_address=ip)
        if user.failed_login_attempts >= settings.max_failed_logins:
            user.failed_login_attempts = 0
            user.locked_until = now + timedelta(minutes=settings.lockout_minutes)
            audit.record(
                db,
                "auth.account_locked",
                actor_id=user.id,
                ip_address=ip,
            )
        db.commit()
        raise AppError(401, "invalid_credentials")

    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login_at = now
    audit.record(db, "auth.login", actor_id=user.id, ip_address=ip)
    return user


def _issue_tokens(db: Session, user: User) -> tuple[str, str]:
    refresh_token = new_refresh_token()
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=_now() + timedelta(days=settings.refresh_token_days),
        )
    )
    return create_access_token(user.id), refresh_token


def _revoke_all(db: Session, user_id: uuid.UUID) -> None:
    db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.user_id == user_id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=_now())
    )


def login(
    db: Session,
    username: str,
    password: str,
    ip: str | None,
) -> tuple[User, str, str]:
    user = authenticate(db, username, password, ip)
    access_token, refresh_token = _issue_tokens(db, user)
    db.commit()
    return user, access_token, refresh_token


def refresh(
    db: Session,
    refresh_token: str,
    ip: str | None,
) -> tuple[User, str, str]:
    """Exchange a refresh token for a new pair.
    Each refresh token works only once."""
    now = _now()
    record = db.scalars(
        select(RefreshToken).where(RefreshToken.token_hash == hash_refresh_token(refresh_token))
    ).one_or_none()
    if record is None:
        raise AppError(401, "invalid_token")

    if record.revoked_at is not None:
        """A used token coming back suggests it was stolen: end all
           of this user's sessions."""
        _revoke_all(db, record.user_id)
        audit.record(
            db,
            "auth.token_reuse_detected",
            actor_id=record.user_id,
            ip_address=ip,
        )
        db.commit()
        raise AppError(401, "invalid_token")

    user = db.get(User, record.user_id)
    if record.expires_at <= now or user is None or not user.is_active:
        raise AppError(401, "invalid_token")

    record.revoked_at = now
    access_token, new_refresh = _issue_tokens(db, user)
    db.commit()
    return user, access_token, new_refresh


def logout(db: Session, refresh_token: str | None, ip: str | None) -> None:
    if not refresh_token:
        return
    record = db.scalars(
        select(RefreshToken).where(RefreshToken.token_hash == hash_refresh_token(refresh_token))
    ).one_or_none()
    if record is not None and record.revoked_at is None:
        record.revoked_at = _now()
        audit.record(db, "auth.logout", actor_id=record.user_id, ip_address=ip)
        db.commit()


def change_password(
    db: Session,
    user: User,
    current_password: str,
    new_password: str,
    ip: str | None,
) -> tuple[str, str]:
    """Set a new password and sign out every other session.
    Return a fresh token pair."""
    if not verify_password(current_password, user.password_hash):
        raise AppError(400, "wrong_current_password")
    validate_new_password(new_password, user.username)

    user.password_hash = hash_password(new_password)
    user.must_change_password = False
    _revoke_all(db, user.id)
    audit.record(db, "auth.password_changed", actor_id=user.id, ip_address=ip)
    tokens = _issue_tokens(db, user)
    db.commit()
    return tokens
