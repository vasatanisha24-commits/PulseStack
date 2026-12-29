from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database import Base
from app.models import Alert, AlertRule, Endpoint, Incident, User
from app.incidents import delete_endpoint_with_history


def test_alert_history_deleted_with_endpoint():
    engine = create_engine('sqlite:///:memory:')
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            u = User(email='alerts@example.com', display_name='Alerts', password_hash='unused')
            db.add(u)
            db.flush()
            e = Endpoint(owner_id=u.id, name='Example', url='https://example.com/')
            db.add(e)
            db.flush()
            endpoint_id = e.id
            now = datetime.now(timezone.utc)
            incident = Incident(endpoint_id=endpoint_id, opened_at=now, last_failure_at=now, failure_count=2)
            db.add(incident)
            db.add(AlertRule(endpoint_id=endpoint_id, failure_threshold=2))
            db.flush()
            alert = Alert(incident_id=incident.id, created_at=now)
            db.add(alert)
            db.commit()
            alert_id = alert.id
            assert delete_endpoint_with_history(db, endpoint_id)
            assert db.get(Alert, alert_id) is None
            assert db.get(AlertRule, endpoint_id) is None
    finally:
        engine.dispose()
