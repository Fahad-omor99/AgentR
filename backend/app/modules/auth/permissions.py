"""Permissions and roles. This file is the source of truth.
The database is synced from it."""

from dataclasses import dataclass

from app.modules.organization.models import LocationType

PERMISSIONS: dict[str, str] = {
    "brand:read": "View brands",
    "brand:manage": "Create, edit and deactivate brands",
    "location:read": "View locations",
    "location:manage": "Create, edit and deactivate locations",
    "user:read": "View user accounts",
    "user:manage": "Create and edit employee and leader accounts",
    "user:manage_privileged": "Create and edit Owner and HR Manager accounts",
    "assignment:manage": "Assign employees to work locations",
    "employee:search": "Search employees by name or availability",
    "audit:read": "View the audit log",
}


@dataclass(frozen=True)
class RoleDefinition:
    key: str
    name: str
    is_company_wide: bool
    location_type: LocationType | None
    permissions: frozenset[str]


ROLES: tuple[RoleDefinition, ...] = (
    RoleDefinition(
        key="owner",
        name="Main Owner",
        is_company_wide=True,
        location_type=None,
        permissions=frozenset(PERMISSIONS),
    ),
    RoleDefinition(
        key="hr_manager",
        name="HR Manager",
        is_company_wide=True,
        location_type=None,
        permissions=frozenset(
            {
                "brand:read",
                "brand:manage",
                "location:read",
                "location:manage",
                "user:read",
                "user:manage",
                "assignment:manage",
                "employee:search",
            }
        ),
    ),
    RoleDefinition(
        key="restaurant_leader",
        name="Restaurant Leader",
        is_company_wide=False,
        location_type=LocationType.RESTAURANT,
        permissions=frozenset(
            {
                "brand:read",
                "location:read",
                "assignment:manage",
                "employee:search",
            }
        ),
    ),
    RoleDefinition(
        key="production_leader",
        name="Production Leader",
        is_company_wide=False,
        location_type=LocationType.PRODUCTION_KITCHEN,
        permissions=frozenset(
            {
                "brand:read",
                "location:read",
                "assignment:manage",
                "employee:search",
            }
        ),
    ),
    RoleDefinition(
        key="employee",
        name="General Employee",
        is_company_wide=False,
        location_type=None,
        permissions=frozenset({"brand:read", "location:read"}),
    ),
)
