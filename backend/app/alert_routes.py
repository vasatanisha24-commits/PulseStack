from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from .auth import get_current_user
from .database import get_db
from .incidents import write_lock
from .models import Alert, AlertRule, Endpoint, Incident, User
from .alert_policy import DEFAULT_FAILURE_THRESHOLD, MAX_FAILURE_THRESHOLD
from .reliability import as_utc

router = APIRouter(tags=['Alerts'])


class RuleUpdate(BaseModel):
    failure_threshold: int = Field(strict=True, ge=1, le=MAX_FAILURE_THRESHOLD)


def owned_alerts(db, user_id):
    return db.query(Alert, Incident, Endpoint).join(
        Incident, Alert.incident_id == Incident.id
    ).join(Endpoint, Incident.endpoint_id == Endpoint.id).filter(Endpoint.owner_id == user_id)


def alert_data(alert, incident, endpoint):
    def timestamp(value):
        return as_utc(value).isoformat() if value else None
    return {'id': alert.id, 'endpoint_id': endpoint.id, 'name': endpoint.name,
            'failure_count': incident.failure_count, 'last_status_code': incident.last_status_code,
            'created_at': timestamp(alert.created_at),
            'acknowledged_at': timestamp(alert.acknowledged_at),
            'resolved_at': timestamp(incident.resolved_at)}


@router.get('/alerts/inbox')
def alert_inbox(limit: int = Query(50, ge=1, le=100),
                db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = owned_alerts(db, user.id).order_by(Alert.created_at.desc(), Alert.id.desc()).limit(limit).all()
    rules = db.query(Endpoint, AlertRule.failure_threshold).outerjoin(
        AlertRule, AlertRule.endpoint_id == Endpoint.id
    ).filter(Endpoint.owner_id == user.id).order_by(Endpoint.name).all()
    return {'alerts': [alert_data(*row) for row in rows],
            'rules': [{'endpoint_id': e.id, 'name': e.name, 'failure_threshold': threshold or DEFAULT_FAILURE_THRESHOLD}
                      for e, threshold in rules]}


@router.put('/{endpoint_id}/alert-rule')
def update_rule(endpoint_id: int, update: RuleUpdate,
                db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    with write_lock:
        endpoint = db.query(Endpoint).filter(Endpoint.id == endpoint_id,
                                            Endpoint.owner_id == user.id).first()
        if endpoint is None:
            raise HTTPException(404, 'Endpoint not found')
        rule = db.get(AlertRule, endpoint_id)
        if rule is None:
            rule = AlertRule(endpoint_id=endpoint_id)
            db.add(rule)
        rule.failure_threshold = update.failure_threshold
        db.commit()
    return {'endpoint_id': endpoint_id, 'failure_threshold': update.failure_threshold}


@router.put('/alerts/{alert_id}/acknowledge')
def acknowledge(alert_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    with write_lock:
        row = owned_alerts(db, user.id).filter(Alert.id == alert_id).first()
        if row is None:
            raise HTTPException(404, 'Alert not found')
        alert, incident, endpoint = row
        if alert.acknowledged_at is None:
            alert.acknowledged_at = datetime.now(timezone.utc)
            db.commit()
        return alert_data(alert, incident, endpoint)

@router.get('/alerts/unread-count')
def unread_count(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    count = owned_alerts(db, user.id).filter(Alert.acknowledged_at.is_(None),
                                             Incident.resolved_at.is_(None)).count()
    return {'unread_open': count}
