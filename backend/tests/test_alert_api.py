from datetime import datetime, timezone
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.auth import create_access_token
from app.database import Base, get_db
from app.models import Alert, Endpoint, Incident, User
from app.routes import router


@pytest.fixture
def inbox(monkeypatch):
    monkeypatch.setenv('PULSESTACK_JWT_SECRET', 'alert-test-only-secret-' * 3)
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    ids = []
    with Session(engine) as db:
        for name in ('a', 'b'):
            user = User(email=f'{name}@example.com', display_name=name, password_hash='unused', is_active=True)
            db.add(user); db.flush()
            endpoint = Endpoint(owner_id=user.id, name=name, url='https://example.com/')
            db.add(endpoint); db.flush()
            now = datetime.now(timezone.utc)
            incident = Incident(endpoint_id=endpoint.id, opened_at=now, last_failure_at=now, failure_count=2)
            db.add(incident); db.flush()
            alert = Alert(incident_id=incident.id, created_at=now)
            db.add(alert); db.flush()
            ids.append((user.id, endpoint.id, alert.id))
        db.commit()
    a, b = ids
    header = {'Authorization': 'Bearer ' + create_access_token(a[0])}
    app = FastAPI()
    app.include_router(router)
    def isolated_db():
        with Session(engine) as db:
            yield db
    app.dependency_overrides[get_db] = isolated_db
    try:
        with TestClient(app) as client:
            yield client, header, a, b
    finally:
        engine.dispose()


def test_inbox_and_acknowledgement_owner_scope(inbox):
    client, header, a, b = inbox
    response = client.get('/api/endpoints/alerts/inbox', headers=header)
    assert response.status_code == 200, response.text
    assert [row['id'] for row in response.json()['alerts']] == [a[2]]
    assert client.put(f'/api/endpoints/alerts/{b[2]}/acknowledge', headers=header).status_code == 404
    path = f'/api/endpoints/alerts/{a[2]}/acknowledge'
    first = client.put(path, headers=header).json()['acknowledged_at']
    assert first
    assert client.put(path, headers=header).json()['acknowledged_at'] == first
    assert client.get('/api/endpoints/alerts/inbox').status_code == 401


def test_rules_validate_and_persist(inbox):
    client, header, a, b = inbox
    path = f'/api/endpoints/{a[1]}/alert-rule'
    assert client.put(path, headers=header, json={'failure_threshold': 4}).status_code == 200
    assert client.put(path, headers=header, json={'failure_threshold': 0}).status_code == 422
    assert client.put(f'/api/endpoints/{b[1]}/alert-rule', headers=header,
                      json={'failure_threshold': 4}).status_code == 404
    rules = client.get('/api/endpoints/alerts/inbox', headers=header).json()['rules']
    assert rules == [{'endpoint_id': a[1], 'name': 'a', 'failure_threshold': 4}]

def test_unread_open_count_is_account_scoped(inbox):
    client, header, a, b = inbox
    assert client.get('/api/endpoints/alerts/unread-count', headers=header).json() == {'unread_open': 1}
    assert client.get('/api/endpoints/alerts/unread-count').status_code == 401
    assert client.put(f'/api/endpoints/alerts/{a[2]}/acknowledge', headers=header).status_code == 200
    assert client.get('/api/endpoints/alerts/unread-count', headers=header).json() == {'unread_open': 0}
