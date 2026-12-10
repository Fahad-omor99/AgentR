import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.auth.models import Permission, Role
from app.modules.auth.permissions import PERMISSIONS, ROLES
from app.seed.reference import sync_reference_data


def test_roles_only_use_defined_permissions():
    for role in ROLES:
        assert role.permissions <= set(PERMISSIONS), role.key


def test_only_the_owner_has_every_permission():
    full_access = [role.key for role in ROLES if role.permissions == set(PERMISSIONS)]
    assert full_access == ["owner"]


def test_leaders_cannot_manage_accounts_or_locations():
    leaders = [role for role in ROLES if role.key.endswith("_leader")]
    assert len(leaders) == 2
    for role in leaders:
        assert "assignment:manage" in role.permissions
        assert not role.permissions & {
            "user:manage",
            "location:manage",
            "brand:manage",
        }


def test_hr_manages_brands_and_locations_but_not_privileged_accounts():
    hr = next(role for role in ROLES if role.key == "hr_manager")
    assert {"brand:manage", "location:manage", "user:manage"} <= hr.permissions
    assert "user:manage_privileged" not in hr.permissions


@pytest.mark.integration
def test_sync_is_idempotent_and_matches_definitions(db: Session):
    sync_reference_data(db)
    sync_reference_data(db)

    assert db.scalar(select(func.count()).select_from(Permission)) == len(PERMISSIONS)
    roles = {role.key: role for role in db.scalars(select(Role))}
    assert set(roles) == {definition.key for definition in ROLES}
    for definition in ROLES:
        stored = {permission.key for permission in roles[definition.key].permissions}
        assert stored == definition.permissions
