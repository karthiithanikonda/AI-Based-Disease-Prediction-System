import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def app():
    return create_app("sqlite://")


@pytest.fixture
def join(app):
    """Creates an account and returns a browser that is signed in to it. The first one is the administrator."""

    def make(name, doctor=None):
        client = TestClient(app, base_url="http://127.0.0.1")
        email = f"{name.lower().replace(' ', '.')}@example.com"
        answer = client.post("/api/register", json={"name": name, "email": email, "password": "long enough", "doctor": doctor})
        assert answer.status_code == 201, answer.text
        client.user = answer.json()
        return client

    return make


@pytest.fixture
def visitor(app):
    return TestClient(app, base_url="http://127.0.0.1")
