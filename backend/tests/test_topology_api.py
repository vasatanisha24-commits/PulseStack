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
def explorer(monkeypatch):
    monkeypatch.setenv('PULSESTACK_JWT_SECRET', 'topology-test-secret-only-' * 3)
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    now = datetime.now(timezone.utc)
    with Session(engine) as db:
        a = User(email='a@example.com',display_name='A',password_hash='unused',is_active=True)
        b = User(email='b@example.com',display_name='B',password_hash='unused',is_active=True)
        db.add_all([a,b]);db.flush()
        active = Endpoint(owner_id=a.id,name='API',url='https://example.com/',is_active=True)
        pending = Endpoint(owner_id=a.id,name='Pending',url='https://example.com/',is_active=True)
        paused = Endpoint(owner_id=a.id,name='Paused',url='https://example.com/',is_active=False)
        private = Endpoint(owner_id=b.id,name='Private',url='https://example.com/',is_active=True)
        db.add_all([active,pending,paused,private]);db.flush()
        ids = active.id,pending.id,paused.id,private.id
        for endpoint, available, latency, age in [(active,False,200,1),(active,True,80,0),(private,False,99,0)]:
            db.add(MonitoringResult(endpoint_id=endpoint.id,is_available=available,response_time=latency,
                                    status_code=200 if available else 503,checked_at=now-timedelta(minutes=age)))
        db.add(Incident(endpoint_id=active.id,opened_at=now-timedelta(minutes=1),
                        last_failure_at=now-timedelta(minutes=1),resolved_at=now,failure_count=1))
        db.commit()
        header={'Authorization':'Bearer '+create_access_token(a.id)}
    app=FastAPI()
    app.include_router(router)
    def test_db():
        with Session(engine) as db:
            yield db
    app.dependency_overrides[get_db]=test_db
    try:
        with TestClient(app) as client:yield client,header,ids
    finally:engine.dispose()


def test_snapshot_only_owned_latest_and_pending(explorer):
    client,header,(active,pending,paused,private)=explorer
    response=client.get('/api/endpoints/topology/snapshot',headers=header)
    assert response.status_code==200,response.text
    nodes={row['id']:row for row in response.json()['nodes']}
    assert set(nodes)=={active,pending,paused}
    assert nodes[active]['response_time']==80
    assert nodes[active]['status']=='operational'
    assert nodes[pending]['status']=='pending'
    assert nodes[paused]['status']=='paused'
    assert client.get('/api/endpoints/topology/snapshot').status_code==401

def test_detail_checks_and_incidents_are_private(explorer):
    client,header,(active,pending,paused,private)=explorer
    response=client.get(f'/api/endpoints/{active}/topology-detail',headers=header)
    assert response.status_code==200,response.text
    result=response.json()
    assert result['sample_count']==2 and result['successful_checks']==1
    assert result['checks'][0]['available'] is True
    assert len(result['incidents'])==1
    assert client.get(f'/api/endpoints/{private}/topology-detail',headers=header).status_code==404
    assert client.get(f'/api/endpoints/{pending}/topology-detail',headers=header).json()['checks']==[]
