from datetime import datetime, timezone
from threading import RLock

from .models import Endpoint, MonitoringResult, Incident, User, ReliabilityTarget, Alert, AlertRule, StatusPageService
from .alert_engine import evaluate_incident_alert

write_lock = RLock()


def persist_check(db, endpoint_id, result):
    with write_lock:
        try:
            endpoint = db.get(
                Endpoint,
                endpoint_id,
                populate_existing=True
            )

            if not endpoint or not endpoint.is_active or endpoint.owner_id is None:
                return None

            owner = db.get(User, endpoint.owner_id)
            if owner is None or not owner.is_active:
                return None

            now = datetime.now(timezone.utc)

            record = MonitoringResult(
                endpoint_id=endpoint_id,
                checked_at=now,
                **result
            )

            db.add(record)

            incident = (
                db.query(Incident)
                .filter(
                    Incident.endpoint_id == endpoint_id,
                    Incident.resolved_at.is_(None)
                )
                .first()
            )

            if not result["is_available"]:

                if incident is None:
                    incident = Incident(
                        endpoint_id=endpoint_id,
                        opened_at=now,
                        last_failure_at=now,
                        failure_count=1,
                        last_status_code=result.get(
                            "status_code"
                        ),
                        last_error=result.get(
                            "error_message"
                        )
                    )

                    db.add(incident)

                else:
                    incident.failure_count += 1
                    incident.last_failure_at = now
                    incident.last_status_code = result.get(
                        "status_code"
                    )
                    incident.last_error = result.get(
                        "error_message"
                    )

                evaluate_incident_alert(db, incident, now)

            elif incident is not None:
                incident.resolved_at = now

            db.commit()
            db.refresh(record)

            return record

        except Exception:
            db.rollback()
            raise


def delete_endpoint_with_history(db, endpoint_id):
    with write_lock:
        try:
            endpoint = db.get(
                Endpoint,
                endpoint_id,
                populate_existing=True
            )

            if endpoint is None:
                return False

            incident_ids = db.query(Incident.id).filter(Incident.endpoint_id == endpoint_id)
            db.query(Alert).filter(Alert.incident_id.in_(incident_ids)).delete(synchronize_session=False)
            db.query(AlertRule).filter(AlertRule.endpoint_id == endpoint_id).delete(synchronize_session=False)

            db.query(Incident).filter(
                Incident.endpoint_id == endpoint_id
            ).delete(synchronize_session=False)

            db.query(MonitoringResult).filter(
                MonitoringResult.endpoint_id == endpoint_id
            ).delete(synchronize_session=False)

            db.query(ReliabilityTarget).filter(
                ReliabilityTarget.endpoint_id == endpoint_id
            ).delete(synchronize_session=False)

            db.query(StatusPageService).filter(StatusPageService.endpoint_id == endpoint_id).delete(synchronize_session=False)
            db.delete(endpoint)

            db.commit()

            return True

        except Exception:
            db.rollback()
            raise
