from collections.abc import Callable, Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import engine, get_db
from app.core.security import hash_password
from app.main import app
from app.modules.auth.models import Role, User
from app.seed.reference import sync_reference_data

PASSWORD = "correct horse battery staple"


@pytest.fixture
def db() -> Iterator[Session]:
    """A session whose changes are always rolled back; tests leave no data
    behind."""
    with engine.connect() as connection:
        transaction = connection.begin()
        session = Session(
            bind=connection,
            join_transaction_mode="create_savepoint",
            expire_on_commit=False,
        )
        try:
            yield session
        finally:
            session.close()
            transaction.rollback()


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    """An API client whose requests use the rolled-back test session."""
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def make_user(db: Session) -> Callable[..., User]:
    def factory(
        username: str = "anna",
        role_key: str = "employee",
        password: str = PASSWORD,
        **fields,
    ) -> User:
        sync_reference_data(db)
        role = db.scalars(select(Role).where(Role.key == role_key)).one()
        fields.setdefault("must_change_password", False)
        user = User(
            username=username,
            full_name="Test User",
            password_hash=hash_password(password),
            role=role,
            **fields,
        )
        db.add(user)
        db.flush()
        return user

    return factory
