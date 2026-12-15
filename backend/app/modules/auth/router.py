from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.errors import AppError
from app.modules.auth import service
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import User
from app.modules.auth.schemas import (
    ChangePasswordRequest,
    LoginRequest,
    TokenResponse,
    UserOut,
)

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_COOKIE = "refresh_token"

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


def _client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        REFRESH_COOKIE,
        token,
        max_age=settings.refresh_token_days * 24 * 3600,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/auth",
    )


def _token_response(user: User, access_token: str) -> TokenResponse:
    return TokenResponse(
        access_token=access_token,
        expires_in=settings.access_token_minutes * 60,
        must_change_password=user.must_change_password,
    )


@router.post("/login")
def login(
    body: LoginRequest,
    request: Request,
    response: Response,
    db: DbSession,
) -> TokenResponse:
    user, access_token, refresh_token = service.login(
        db, body.username, body.password, _client_ip(request)
    )
    _set_refresh_cookie(response, refresh_token)
    return _token_response(user, access_token)


@router.post("/refresh")
def refresh(
    request: Request,
    response: Response,
    db: DbSession,
    refresh_token: Annotated[str | None, Cookie()] = None,
) -> TokenResponse:
    if not refresh_token:
        raise AppError(401, "invalid_token")
    user, access_token, new_refresh_token = service.refresh(db, refresh_token, _client_ip(request))
    _set_refresh_cookie(response, new_refresh_token)
    return _token_response(user, access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    response: Response,
    db: DbSession,
    refresh_token: Annotated[str | None, Cookie()] = None,
) -> None:
    service.logout(db, refresh_token, _client_ip(request))
    response.delete_cookie(REFRESH_COOKIE, path="/auth")


@router.post("/change-password")
def change_password(
    body: ChangePasswordRequest,
    request: Request,
    response: Response,
    db: DbSession,
    user: CurrentUser,
) -> TokenResponse:
    access_token, refresh_token = service.change_password(
        db, user, body.current_password, body.new_password, _client_ip(request)
    )
    _set_refresh_cookie(response, refresh_token)
    return _token_response(user, access_token)


@router.get("/me")
def me(user: CurrentUser) -> UserOut:
    return UserOut.from_user(user)
