"""Creates clearly marked demo brands and locations for local development.
Real company data is entered through the application,
never through this file.
Run with: python -m app.seed.demo"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.modules.organization.models import Brand, Location, LocationType

DEMO_BRANDS = ("Demo Brand A", "Demo Brand B", "Demo Brand C")

DEMO_LOCATIONS = (
    ("Demo Restaurant A1", LocationType.RESTAURANT, "Demo Brand A"),
    ("Demo Restaurant A2", LocationType.RESTAURANT, "Demo Brand A"),
    ("Demo Restaurant B1", LocationType.RESTAURANT, "Demo Brand B"),
    ("Demo Restaurant C1", LocationType.RESTAURANT, "Demo Brand C"),
    ("Demo Kitchen 1", LocationType.PRODUCTION_KITCHEN, None),
    ("Demo Kitchen 2", LocationType.PRODUCTION_KITCHEN, None),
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


if __name__ == "__main__":
    if settings.app_env == "production":
        raise SystemExit("Demo data must not be loaded in production.")
    with SessionLocal() as session:
        load_demo_data(session)
        session.commit()
    print("Demo brands and locations are loaded.")
