import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def free_headers():
    return {"Authorization": "Bearer free-token"}


@pytest.fixture
def premium_headers():
    return {"Authorization": "Bearer premium-token"}


@pytest.fixture
def grace_headers():
    return {"Authorization": "Bearer grace-token"}


@pytest.fixture
def expired_grace_headers():
    return {"Authorization": "Bearer expired-grace-token"}
