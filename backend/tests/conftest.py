from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session

from app.core.database import engine


@pytest.fixture
def db() -> Iterator[Session]:
    """A session whose changes are always rolled back."""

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
