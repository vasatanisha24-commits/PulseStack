import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.monitor import validate_target


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSession = sessionmaker(bind=engine)

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    engine.dispose()


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["application"] == "PulseStack"


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_endpoint(client):
    response = client.post(
        "/api/endpoints/",
        json={
            "name": "Example API",
            "url": "https://example.com",
            "method": "GET"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Example API"


def test_list_endpoints(client):
    response = client.get("/api/endpoints/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_missing_endpoint(client):
    response = client.get("/api/endpoints/999")
    assert response.status_code == 404


def test_delete_endpoint(client):
    response = client.post(
        "/api/endpoints/",
        json={
            "name": "Temporary endpoint",
            "url": "https://example.com"
        }
    )

    endpoint_id = response.json()["id"]

    response = client.delete(
        f"/api/endpoints/{endpoint_id}"
    )

    assert response.status_code == 200

    assert client.get(
        f"/api/endpoints/{endpoint_id}"
    ).status_code == 404


def test_invalid_url(client):
    response = client.post(
        "/api/endpoints/",
        json={
            "name": "Invalid endpoint",
            "url": "not-a-url"
        }
    )

    assert response.status_code == 422


def test_private_target_rejected():
    with pytest.raises(ValueError):
        validate_target("https://127.0.0.1")


def test_approved_target():
    validate_target("https://example.com")


def test_monitoring_history(client, monkeypatch):
    from app import routes

    monkeypatch.setattr(
        routes,
        "check_endpoint",
        lambda url, method: {
            "status_code": 200,
            "response_time": 125.5,
            "is_available": True,
            "error_message": None
        }
    )

    response = client.post(
        "/api/endpoints/",
        json={
            "name": "History test",
            "url": "https://example.com"
        }
    )

    endpoint_id = response.json()["id"]

    check = client.post(
        f"/api/endpoints/{endpoint_id}/check"
    )

    assert check.status_code == 200

    history = client.get(
        f"/api/endpoints/{endpoint_id}/history"
    )

    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["response_time"] == 125.5
    assert history.json()[0]["is_available"] is True


def test_missing_endpoint_history(client):
    response = client.get(
        "/api/endpoints/999/history"
    )
    assert response.status_code == 404


def test_unapproved_target_registration(client):
    response = client.post(
        "/api/endpoints/",
        json={
            "name": "Restricted target",
            "url": "https://example.org"
        }
    )

    assert response.status_code == 400


def test_incident_api_lifecycle(client, monkeypatch):
    from app import routes

    endpoint = client.post(
        "/api/endpoints/",
        json={
            "name": "Incident test",
            "url": "https://example.com"
        }
    ).json()

    endpoint_id = endpoint["id"]

    monkeypatch.setattr(
        routes,
        "check_endpoint",
        lambda url, method: {
            "status_code": 503,
            "response_time": 200,
            "is_available": False,
            "error_message": None
        }
    )

    client.post(f"/api/endpoints/{endpoint_id}/check")
    client.post(f"/api/endpoints/{endpoint_id}/check")

    incidents = client.get(
        "/api/incidents/?status=open"
    ).json()

    assert len(incidents) == 1
    assert incidents[0]["failure_count"] == 2

    monkeypatch.setattr(
        routes,
        "check_endpoint",
        lambda url, method: {
            "status_code": 200,
            "response_time": 100,
            "is_available": True,
            "error_message": None
        }
    )

    client.post(f"/api/endpoints/{endpoint_id}/check")

    assert client.get(
        "/api/incidents/?status=open"
    ).json() == []

    resolved = client.get(
        "/api/incidents/?status=resolved"
    ).json()

    assert len(resolved) == 1
    assert resolved[0]["resolved_at"] is not None

    client.delete(f"/api/endpoints/{endpoint_id}")

    assert client.get("/api/incidents/").json() == []


def test_invalid_incident_status(client):
    response = client.get(
        "/api/incidents/?status=invalid"
    )
    assert response.status_code == 422


def test_pause_and_resume_endpoint(client):
    response = client.post(
        "/api/endpoints/",
        json={
            "name": "Controllable service",
            "url": "https://example.com"
        }
    )

    endpoint_id = response.json()["id"]

    paused = client.patch(
        f"/api/endpoints/{endpoint_id}/state",
        json={"is_active": False}
    )

    assert paused.status_code == 200
    assert paused.json()["is_active"] is False

    check = client.post(
        f"/api/endpoints/{endpoint_id}/check"
    )

    assert check.status_code == 400

    resumed = client.patch(
        f"/api/endpoints/{endpoint_id}/state",
        json={"is_active": True}
    )

    assert resumed.status_code == 200
    assert resumed.json()["is_active"] is True


def test_update_missing_endpoint(client):
    response = client.patch(
        "/api/endpoints/999/state",
        json={"is_active": False}
    )

    assert response.status_code == 404


def test_auth_registration_and_login(client):
    data = {"email":"demo@example.com", "display_name":"Demo", "password":"local-test-password"}
    response = client.post("/api/auth/register", json=data)
    assert response.status_code == 201
    assert "password" not in response.json()
    assert "password_hash" not in response.json()
    login = client.post("/api/auth/login", json={"email": data["email"], "password":data["password"]})
    assert login.status_code == 200
    profile = client.get("/api/auth/me", headers={"Authorization":"Bearer " + login.json()["access_token"]})
    assert profile.status_code == 200
    assert profile.json()["email"] == data["email"]

def test_auth_invalid_credentials(client):
    assert client.post("/api/auth/login",json={"email":"unknown@example.com","password":"wrong-password"}).status_code == 401

def test_auth_rejects_unauthenticated_profile(client):
    assert client.get("/api/auth/me").status_code == 401

def test_auth_rejects_duplicate_account(client):
    data={"email":"duplicate@example.com","display_name":"Demo","password":"local-test-password"}
    assert client.post("/api/auth/register",json=data).status_code == 201
    assert client.post("/api/auth/register",json=data).status_code == 409
