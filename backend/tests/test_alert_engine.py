from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database import Base
from app.models import Alert, AlertRule, Endpoint, Incident, User
from app.incidents import persist_check


def test_alert_threshold_single_notification_and_recovery():
    engine = create_engine('sqlite:///:memory:')
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            u = User(email='engine@example.com', display_name='Engine', password_hash='unused', is_active=True)
            db.add(u)
            db.flush()
            e = Endpoint(owner_id=u.id, name='Example', url='https://example.com/', is_active=True)
            db.add(e)
            db.flush()
            endpoint_id = e.id
            db.add(AlertRule(endpoint_id=endpoint_id, failure_threshold=3))
            db.commit()
            failure = dict(status_code=503, response_time=50, is_available=False, error_message='Unavailable')
            success = dict(status_code=200, response_time=10, is_available=True, error_message=None)
            for _ in range(2):
                persist_check(db, endpoint_id, failure)
            assert db.query(Alert).count() == 0
            persist_check(db, endpoint_id, failure)
            persist_check(db, endpoint_id, failure)
            assert db.query(Alert).count() == 1
            persist_check(db, endpoint_id, success)
            assert db.query(Incident).first().resolved_at is not None
            for _ in range(3):
                persist_check(db, endpoint_id, failure)
            assert db.query(Alert).count() == 2
    finally:
        engine.dispose()
