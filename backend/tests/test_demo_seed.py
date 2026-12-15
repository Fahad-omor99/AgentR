import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import LocationType, User
from app.seed.demo import load_demo_data, load_demo_users

pytestmark = pytest.mark.integration


def test_demo_seed_is_idempotent_and_assigns_matching_locations(db: Session):
    for _ in range(2):
        load_demo_data(db)
        load_demo_users(db, "a demo password")

    users = {u.role.key: u for u in db.scalars(select(User).where(User.username.like("demo.%")))}

    assert len(users) == 5
    assert users["owner"].home_location is None
    assert users["restaurant_leader"].home_location.type == LocationType.RESTAURANT
    assert users["production_leader"].home_location.type == LocationType.PRODUCTION_KITCHEN
