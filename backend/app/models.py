"""Importing every model so Alembic and SQLAlchemy see the complete schema."""

from app.modules.audit.models import AuditLog
from app.modules.auth.models import (
    AssignmentStatus,
    LocationAssignment,
    Permission,
    RefreshToken,
    Role,
    User,
    role_permissions,
)
from app.modules.organization.models import Brand, Location, LocationType

__all__ = [
    "AssignmentStatus",
    "AuditLog",
    "Brand",
    "Location",
    "LocationAssignment",
    "LocationType",
    "Permission",
    "RefreshToken",
    "Role",
    "User",
    "role_permissions",
]
