"""Imports every model so Alembic and SQLAlchemy see the complete schema."""

from app.modules.auth.models import (
    AssignmentStatus,
    LocationAssignment,
    Permission,
    Role,
    User,
    role_permissions,
)
from app.modules.organization.models import Brand, Location, LocationType

__all__ = [
    "AssignmentStatus",
    "Brand",
    "Location",
    "LocationAssignment",
    "LocationType",
    "Permission",
    "Role",
    "User",
    "role_permissions",
]
