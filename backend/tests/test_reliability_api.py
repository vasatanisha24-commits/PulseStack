from datetime import datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.auth import create_access_token
from app.database import Base, get_db
from app.models import Endpoint, Incident, MonitoringResult, User
from app.routes import router


@pytest.fixture
def reporting_client(monkeypatch):
    monkeypatch.setenv('PULSESTACK_JWT_SECRET', 'test-only-secret-reliability-' * 3)
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    now = datetime.now(timezone.utc)
    with Session(engine) as db:
        a = User(email='a@example.com', display_name='A', password_hash='unused', is_active=True)
        b = User(email='b@example.com', display_name='B', password_hash='unused', is_active=True)
        db.add_all([a, b]); db.flush()
        service = Endpoint(owner_id=a.id, name='A service', url='https://example.com/', method='GET')
        empty = Endpoint(owner_id=a.id, name='Empty', url='https://example.com/', method='GET')
        other = Endpoint(owner_id=b.id, name='Private B', url='https://example.com/', method='GET')
        db.add_all([service, empty, other]); db.flush()
        ids = service.id, empty.id, other.id
        headers = {'Authorization': 'Bearer ' + create_access_token(a.id)}
        for endpoint, available, age in [(service, True, 2), (service, False, 1),
                                         (service, True, 9), (other, False, 1)]:
            db.add(MonitoringResult(endpoint_id=endpoint.id, is_available=available,
                                    checked_at=now - timedelta(days=age)))
        db.add(Incident(endpoint_id=service.id, opened_at=now - timedelta(days=2),
                        last_failure_at=now - timedelta(days=2),
                        resolved_at=now - timedelta(days=2) + timedelta(minutes=10), failure_count=1))
        db.commit()

    app = FastAPI()
    app.include_router(router)

    def get_test_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = get_test_db
    try:
        with TestClient(app) as client:
            yield client, headers, ids
    finally:
        engine.dispose()


def test_report_scopes_data_and_selected_window(reporting_client):
    client, headers, (service, empty, other) = reporting_client
    response = client.get('/api/endpoints/reliability/summary?days=7', headers=headers)
    assert response.status_code == 200, response.text
    report = response.json()
    rows = {row['endpoint_id']: row for row in report['services']}
    assert set(rows) == {service, empty}
    assert rows[service]['sample_count'] == 2
    assert rows[service]['success_rate'] == 50
    assert rows[service]['observed_incident_seconds'] == 600
    assert rows[service]['resolved_incidents'] == 1
    assert rows[empty]['status'] == 'no_data'
    assert report['measurement'] == 'observed_check_success'
    long_rows = client.get('/api/endpoints/reliability/summary?days=30', headers=headers).json()['services']
    assert next(row for row in long_rows if row['endpoint_id'] == service)['sample_count'] == 3


def test_target_persisted_and_private(reporting_client):
    client, headers, (service, _, other) = reporting_client
    path = f'/api/endpoints/{service}/reliability-target'
    assert client.put(path, headers=headers, json={'target_basis_points': 9500}).status_code == 200
    rows = client.get('/api/endpoints/reliability/summary', headers=headers).json()['services']
    assert next(row for row in rows if row['endpoint_id'] == service)['target_basis_points'] == 9500
    assert client.put(path, headers=headers, json={'target_basis_points': 10001}).status_code == 422
    assert client.put(path, headers=headers, json={'target_basis_points': 9900.5}).status_code == 422
    assert client.put(f'/api/endpoints/{other}/reliability-target', headers=headers,
                      json={'target_basis_points': 9900}).status_code == 404


def test_reports_require_auth_and_validate_window(reporting_client):
    client, headers, (service, _, _) = reporting_client
    assert client.get('/api/endpoints/reliability/summary').status_code == 401
    assert client.put(f'/api/endpoints/{service}/reliability-target', json={'target_basis_points': 9900}).status_code == 401
    assert client.get('/api/endpoints/reliability/summary?days=91', headers=headers).status_code == 422
