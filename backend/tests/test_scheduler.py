from datetime import datetime, timedelta, timezone

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import User
from app.models import Endpoint, MonitoringResult
from app.scheduler import run_due_checks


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


def fake_check(url, method):
    return {
        "status_code": 200,
        "response_time": 120.5,
        "is_available": True,
        "error_message": None
    }


def test_scheduler_checks_new_endpoint(sessions):
    with sessions() as db:
        db.add(
            Endpoint(owner_id=1, 
                name="Example",
                url="https://example.com",
                method="GET"
            )
        )
        db.commit()

    count = run_due_checks(
        session_factory=sessions,
        checker=fake_check
    )

    assert count == 1

    with sessions() as db:
        result = db.query(MonitoringResult).one()

        assert result.status_code == 200
        assert result.response_time == 120.5


def test_scheduler_skips_recent_checks(sessions):
    with sessions() as db:
        endpoint = Endpoint(owner_id=1, 
            name="Recent service",
            url="https://example.com"
        )
        db.add(endpoint)
        db.commit()

        db.add(
            MonitoringResult(
                endpoint_id=endpoint.id,
                status_code=200,
                response_time=100,
                is_available=True
            )
        )
        db.commit()

    count = run_due_checks(
        session_factory=sessions,
        checker=fake_check
    )

    assert count == 0


def test_scheduler_checks_expired_history(sessions):
    with sessions() as db:
        endpoint = Endpoint(owner_id=1, 
            name="Old service",
            url="https://example.com"
        )
        db.add(endpoint)
        db.commit()

        db.add(
            MonitoringResult(
                endpoint_id=endpoint.id,
                status_code=200,
                is_available=True,
                checked_at=(
                    datetime.now(timezone.utc)
                    - timedelta(minutes=10)
                )
            )
        )
        db.commit()

    count = run_due_checks(
        session_factory=sessions,
        checker=fake_check
    )

    assert count == 1


def test_scheduler_ignores_inactive_endpoints(sessions):
    with sessions() as db:
        db.add(
            Endpoint(owner_id=1, 
                name="Disabled service",
                url="https://example.com",
                is_active=False
            )
        )
        db.commit()

    count = run_due_checks(
        session_factory=sessions,
        checker=fake_check
    )

    assert count == 0


def test_scheduler_respects_batch_size(sessions):
    with sessions() as db:
        for index in range(3):
            db.add(
                Endpoint(owner_id=1, 
                    name=f"Service {index}",
                    url="https://example.com"
                )
            )
        db.commit()

    count = run_due_checks(
        batch_size=2,
        session_factory=sessions,
        checker=fake_check
    )

    assert count == 2


def test_scheduler_records_failure_incident(sessions):
    from app.models import Incident

    with sessions() as db:
        db.add(
            Endpoint(owner_id=1, 
                name="Unavailable service",
                url="https://example.com"
            )
        )
        db.commit()

    def failed_check(url, method):
        return {
            "status_code": 503,
            "response_time": 200,
            "is_available": False,
            "error_message": None
        }

    count = run_due_checks(
        session_factory=sessions,
        checker=failed_check
    )

    assert count == 1

    with sessions() as db:
        incident = db.query(Incident).one()
        assert incident.failure_count == 1
        assert incident.resolved_at is None
