import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.core.database import get_db
from app.main import app

client = TestClient(app)


class BrokenSession:
    def execute(self, *args, **kwargs):
        raise OperationalError("select 1", {}, Exception("connection refused"))


def test_health_does_not_need_the_database():
    app.dependency_overrides[get_db] = lambda: BrokenSession()
    try:
        response = client.get("/health")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_returns_503_when_database_is_down():
    app.dependency_overrides[get_db] = lambda: BrokenSession()
    try:
        response = client.get("/ready")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 503
    assert response.json()["database"] == "unavailable"


@pytest.mark.integration
def test_ready_with_real_database():
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["database"] == "ok"
