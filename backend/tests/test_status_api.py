from datetime import datetime,timezone
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.auth import create_access_token
from app.database import Base,get_db
from app.models import Endpoint,Incident,MonitoringResult,User
from app.routes import router


@pytest.fixture
def status_client(monkeypatch):
    monkeypatch.setenv('PULSESTACK_JWT_SECRET','status-page-test-secret-only-'*3)
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    now=datetime.now(timezone.utc)
    with Session(engine) as db:
        a=User(email='first@example.com',display_name='First',password_hash='unused',is_active=True)
        b=User(email='second@example.com',display_name='Second',password_hash='unused',is_active=True)
        db.add_all([a,b]);db.flush()
        chosen=Endpoint(owner_id=a.id,name='Private name',url='https://example.com/private',is_active=True)
        hidden=Endpoint(owner_id=a.id,name='Hidden',url='https://example.com/hidden',is_active=True)
        other=Endpoint(owner_id=b.id,name='Other account',url='https://example.com/other',is_active=True)
        db.add_all([chosen,hidden,other]);db.flush()
        ids=chosen.id,hidden.id,other.id
        for e in (chosen,hidden,other):
            db.add(MonitoringResult(endpoint_id=e.id,is_available=False,status_code=503,response_time=100,
                                    error_message='private error',checked_at=now))
            db.add(Incident(endpoint_id=e.id,opened_at=now,last_failure_at=now,failure_count=2,last_error='private error'))
        db.commit()
        header={'Authorization':'Bearer '+create_access_token(a.id)}
        other_header={'Authorization':'Bearer '+create_access_token(b.id)}
    app=FastAPI();app.include_router(router)
    def test_db():
        with Session(engine) as db:yield db
    app.dependency_overrides[get_db]=test_db
    try:
        with TestClient(app) as client:yield client,header,other_header,ids
    finally:engine.dispose()


BASE_URL='/api/endpoints/status-page'


def make_draft(client,header,chosen):
    response=client.put(BASE_URL+'/settings',headers=header,
                        json={'title':'Demo status','services':[{'endpoint_id':chosen,'label':'Public API'}]})
    assert response.status_code==200,response.text
    return response.json()


def test_draft_requires_ownership_and_explicit_publication(status_client):
    client,a,b,(chosen,hidden,other)=status_client
    assert client.get(BASE_URL+'/settings').status_code==401
    assert client.put(BASE_URL+'/settings',headers=a,json={'title':'Wrong','services':[{'endpoint_id':other,'label':'Leak'}]}).status_code==404
    draft=make_draft(client,a,chosen)
    assert not draft['is_published']
    assert {s['endpoint_id'] for s in draft['services']}=={chosen,hidden}
    assert client.get(BASE_URL+'/settings',headers=b).json()['slug'] is None
    published=client.post(BASE_URL+'/publish',headers=a).json()
    assert published['is_published']
    assert client.post(BASE_URL+'/unpublish',headers=a).json()['is_published'] is False

def test_public_payload_redacted_and_link_can_be_revoked(status_client):
    client,a,b,(chosen,hidden,other)=status_client
    draft=make_draft(client,a,chosen)
    slug=draft['slug']
    path=BASE_URL+'/public/'+slug
    assert client.get(path).status_code==404
    assert client.post(BASE_URL+'/publish',headers=a).status_code==200
    response=client.get(path)
    assert response.status_code==200,response.text
    data=response.json()
    assert data['overall_status']=='degraded'
    assert [s['label'] for s in data['services']]==['Public API']
    assert set(data['services'][0])=={'label','status','checked_at'}
    for private in ('Private name','private error','example.com','Other account','Hidden'):
        assert private not in response.text
    assert response.headers['cache-control']=='no-store'
    replacement=client.post(BASE_URL+'/rotate',headers=a).json()['slug']
    assert replacement!=slug
    assert client.get(path).status_code==404
    assert client.get(BASE_URL+'/public/'+replacement).status_code==200
    client.post(BASE_URL+'/unpublish',headers=a)
    assert client.get(BASE_URL+'/public/'+replacement).status_code==404

def test_public_incidents_only_include_selected_services(status_client):
    client,a,b,(chosen,hidden,other)=status_client
    slug=make_draft(client,a,chosen)['slug']
    client.post(BASE_URL+'/publish',headers=a)
    incidents=client.get(BASE_URL+'/public/'+slug).json()['incidents']
    assert len(incidents)==1
    assert set(incidents[0])=={'label','opened_at','resolved_at'}
    assert incidents[0]['label']=='Public API'
    assert incidents[0]['resolved_at'] is None
