import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import User
from app.models import Endpoint, Incident, MonitoringResult
from app.incidents import persist_check


@pytest.fixture
def sessions():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    factory = sessionmaker(bind=engine)

    with factory() as db:
        db.add(User(id=1, email="owner@example.com", display_name="Test Owner", password_hash="unused-test-hash"))
        db.commit()

    yield factory

    engine.dispose()


def result(available):
    return {
        "status_code": 200 if available else 503,
        "response_time": 150.0,
        "is_available": available,
        "error_message": None
    }


def create_endpoint(db):
    endpoint = Endpoint(owner_id=1, 
        name="Test service",
        url="https://example.com"
    )

    db.add(endpoint)
    db.commit()

    return endpoint.id


def test_failure_opens_incident(sessions):
    with sessions() as db:
        endpoint_id = create_endpoint(db)

        persist_check(
            db, endpoint_id, result(False)
        )

        incident = db.query(Incident).one()

        assert incident.resolved_at is None
        assert incident.failure_count == 1


def test_repeated_failures_update_same_incident(sessions):
    with sessions() as db:
        endpoint_id = create_endpoint(db)

        persist_check(
            db, endpoint_id, result(False)
        )

        persist_check(
            db, endpoint_id, result(False)
        )

        incident = db.query(Incident).one()

        assert incident.failure_count == 2
        assert db.query(MonitoringResult).count() == 2


def test_success_resolves_incident(sessions):
    with sessions() as db:
        endpoint_id = create_endpoint(db)

        persist_check(
            db, endpoint_id, result(False)
        )

        persist_check(
            db, endpoint_id, result(True)
        )

        incident = db.query(Incident).one()

        assert incident.resolved_at is not None


def test_new_failure_after_recovery_opens_new_incident(sessions):
    with sessions() as db:
        endpoint_id = create_endpoint(db)

        persist_check(
            db, endpoint_id, result(False)
        )

        persist_check(
            db, endpoint_id, result(True)
        )

        persist_check(
            db, endpoint_id, result(False)
        )

        assert db.query(Incident).count() == 2

        assert db.query(Incident).filter(
            Incident.resolved_at.is_(None)
        ).count() == 1
