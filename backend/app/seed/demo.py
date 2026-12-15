"""Creating clearly marked demo brands, locations and users for local
development. Real company data is entered through the application,
never through this file. Run with: python -m app.seed.demo"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.auth.models import Role, User
from app.modules.organization.models import Brand, Location, LocationType
from app.seed.reference import sync_reference_data

DEMO_BRANDS = ("Demo Brand A", "Demo Brand B", "Demo Brand C")

DEMO_LOCATIONS = (
    ("Demo Restaurant A1", LocationType.RESTAURANT, "Demo Brand A"),
    ("Demo Restaurant A2", LocationType.RESTAURANT, "Demo Brand A"),
    ("Demo Restaurant B1", LocationType.RESTAURANT, "Demo Brand B"),
    ("Demo Restaurant C1", LocationType.RESTAURANT, "Demo Brand C"),
    ("Demo Kitchen 1", LocationType.PRODUCTION_KITCHEN, None),
    ("Demo Kitchen 2", LocationType.PRODUCTION_KITCHEN, None),
)

DEMO_USERS = (
    ("demo.owner", "Demo Owner", "owner", None),
    ("demo.hr", "Demo HR Manager", "hr_manager", None),
    (
        "demo.restaurant",
        "Demo Restaurant Leader",
        "restaurant_leader",
        "Demo Restaurant A1",
    ),
    (
        "demo.kitchen",
        "Demo Production Leader",
        "production_leader",
        "Demo Kitchen 1",
    ),
    ("demo.employee", "Demo Employee", "employee", "Demo Restaurant A1"),
)


def load_demo_data(db: Session) -> None:
    brands = {b.name: b for b in db.scalars(select(Brand))}
    for name in DEMO_BRANDS:
        if name not in brands:
            brands[name] = Brand(name=name)
            db.add(brands[name])

    existing = set(db.scalars(select(Location.name)))
    for name, location_type, brand_name in DEMO_LOCATIONS:
        if name not in existing:
            brand = brands[brand_name] if brand_name else None
            db.add(Location(name=name, type=location_type, brand=brand))

    db.flush()


def load_demo_users(db: Session, password: str) -> None:
    sync_reference_data(db)
    roles = {role.key: role for role in db.scalars(select(Role))}
    locations = {location.name: location for location in db.scalars(select(Location))}
    existing = set(db.scalars(select(func.lower(User.username))))
    for username, full_name, role_key, location_name in DEMO_USERS:
        if username in existing:
            continue
        db.add(
            User(
                username=username,
                full_name=full_name,
                password_hash=hash_password(password),
                must_change_password=False,
                role=roles[role_key],
                home_location=(locations[location_name] if location_name else None),
            )
        )
    db.flush()


if __name__ == "__main__":
    if settings.app_env == "production":
        raise SystemExit("Demo data must not be loaded in production.")
    with SessionLocal() as session:
        load_demo_data(session)
        if settings.demo_user_password:
            load_demo_users(session, settings.demo_user_password)
        session.commit()
    print("Demo brands and locations are loaded.")
    if settings.demo_user_password:
        print("Demo users are loaded (password: DEMO_USER_PASSWORD from .env).")
    else:
        print("Set DEMO_USER_PASSWORD in .env (12+ characters) to create demo users.")
