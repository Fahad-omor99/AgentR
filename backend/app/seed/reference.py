"""Creates or updates roles and permissions from app.modules.auth.permissions.
Safe to run repeatedly, and required in every environment.
Run with: python -m app.seed.reference"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.modules.auth.models import Permission, Role
from app.modules.auth.permissions import PERMISSIONS, ROLES


def sync_reference_data(db: Session) -> None:
    permissions = {p.key: p for p in db.scalars(select(Permission))}

    for key, permission in list(permissions.items()):
        if key not in PERMISSIONS:
            db.delete(permission)
            del permissions[key]

    for key, description in PERMISSIONS.items():
        permission = permissions.get(key) or Permission(key=key)
        permission.description = description
        db.add(permission)
        permissions[key] = permission

    roles = {r.key: r for r in db.scalars(select(Role))}
    for definition in ROLES:
        role = roles.get(definition.key) or Role(key=definition.key)
        role.name = definition.name
        role.is_company_wide = definition.is_company_wide
        role.location_type = definition.location_type
        role.permissions = [permissions[key] for key in sorted(definition.permissions)]
        db.add(role)

    db.flush()


if __name__ == "__main__":
    with SessionLocal() as session:
        sync_reference_data(session)
        session.commit()
    print(f"Synced {len(PERMISSIONS)} permissions and {len(ROLES)} roles.")
