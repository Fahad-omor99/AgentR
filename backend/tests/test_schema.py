from datetime import date

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    Brand,
    Location,
    LocationAssignment,
    LocationType,
    Role,
    User,
)
from app.seed.reference import sync_reference_data

pytestmark = pytest.mark.integration


def make_user(db: Session, username: str, role_key: str = "employee") -> User:
    sync_reference_data(db)
    role = db.scalars(select(Role).where(Role.key == role_key)).one()
    user = User(
        username=username,
        full_name="Test User",
        password_hash="not-a-real-hash",
        role=role,
    )
    db.add(user)
    db.flush()
    return user


def test_kitchen_cannot_belong_to_a_brand(db: Session):
    brand = Brand(name="Test Brand")
    db.add(
        Location(
            name="Test Kitchen",
            type=LocationType.PRODUCTION_KITCHEN,
            brand=brand,
        )
    )
    with pytest.raises(IntegrityError):
        db.flush()


def test_restaurant_can_belong_to_a_brand(db: Session):
    brand = Brand(name="Test Brand")
    db.add(
        Location(
            name="Test Restaurant",
            type=LocationType.RESTAURANT,
            brand=brand,
        )
    )
    db.flush()


def test_location_names_are_unique(db: Session):
    db.add_all(
        [
            Location(name="Same Name", type=LocationType.RESTAURANT),
            Location(name="Same Name", type=LocationType.PRODUCTION_KITCHEN),
        ]
    )
    with pytest.raises(IntegrityError):
        db.flush()


def test_usernames_are_unique_ignoring_case(db: Session):
    make_user(db, "Anna.Schmidt")
    with pytest.raises(IntegrityError):
        make_user(db, "anna.schmidt")


def test_assignment_cannot_end_before_it_starts(db: Session):
    user = make_user(db, "part.timer")
    location = Location(name="Test Restaurant", type=LocationType.RESTAURANT)
    db.add(location)
    db.flush()
    db.add(
        LocationAssignment(
            user=user,
            location=location,
            start_date=date(2026, 5, 10),
            end_date=date(2026, 5, 1),
            assigned_by_id=user.id,
        )
    )
    with pytest.raises(IntegrityError):
        db.flush()


def test_assignment_may_be_open_ended(db: Session):
    user = make_user(db, "cover.leader")
    location = Location(name="Test Restaurant", type=LocationType.RESTAURANT)
    db.add(location)
    db.flush()
    db.add(
        LocationAssignment(
            user=user,
            location=location,
            start_date=date(2026, 5, 1),
            assigned_by_id=user.id,
        )
    )
    db.flush()
