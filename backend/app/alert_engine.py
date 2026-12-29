from .alert_policy import DEFAULT_FAILURE_THRESHOLD, should_raise_alert
from .models import Alert, AlertRule


def evaluate_incident_alert(db, incident, now):
    """Called in the same transaction as the monitoring result/incident."""
    db.flush()
    rule = db.get(AlertRule, incident.endpoint_id)
    threshold = rule.failure_threshold if rule else DEFAULT_FAILURE_THRESHOLD
    existing = db.query(Alert).filter(Alert.incident_id == incident.id).first()
    if should_raise_alert(incident.failure_count, threshold, existing is not None):
        alert = Alert(incident_id=incident.id, created_at=now)
        db.add(alert)
        return alert
    return existing
