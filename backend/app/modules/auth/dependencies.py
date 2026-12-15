from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import AppError
from app.core.security import decode_access_token
from app.modules.auth.models import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """The signed-in user, loaded from the database so deactivation takes
    effect."""
    user_id = decode_access_token(credentials.credentials) if credentials else None
    user = db.get(User, user_id) if user_id else None
    if user is None or not user.is_active:
        raise AppError(401, "not_authenticated")
    return user


def get_active_user(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Like get_current_user, but blocks accounts that still have a temporary
    password."""
    if user.must_change_password:
        raise AppError(403, "password_change_required")
    return user
