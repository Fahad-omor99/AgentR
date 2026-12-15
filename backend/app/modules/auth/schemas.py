import uuid

from pydantic import BaseModel, Field

from app.modules.auth.models import User


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    must_change_password: bool


class UserOut(BaseModel):
    id: uuid.UUID
    username: str
    full_name: str
    email: str | None
    language: str
    must_change_password: bool
    role: str
    role_name: str
    home_location_id: uuid.UUID | None
    permissions: list[str]

    @classmethod
    def from_user(cls, user: User) -> "UserOut":
        return cls(
            id=user.id,
            username=user.username,
            full_name=user.full_name,
            email=user.email,
            language=user.language,
            must_change_password=user.must_change_password,
            role=user.role.key,
            role_name=user.role.name,
            home_location_id=user.home_location_id,
            permissions=[permission.key for permission in user.role.permissions],
        )
