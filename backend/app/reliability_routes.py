from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import case, func, or_
from sqlalchemy.orm import Session

from .auth import get_current_user
from .database import get_db
from .incidents import write_lock
from .models import Endpoint, Incident, MonitoringResult, ReliabilityTarget, User
from .reliability import DEFAULT_TARGET_BPS, MIN_TARGET_BPS, check_reliability, incident_overlap_seconds

router = APIRouter(tags=['Reliability'])


class TargetUpdate(BaseModel):
    target_basis_points: int = Field(strict=True, ge=MIN_TARGET_BPS, le=10000)


@router.put('/{endpoint_id}/reliability-target')
def set_reliability_target(endpoint_id: int, update: TargetUpdate,
                           db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    with write_lock:
        endpoint = db.query(Endpoint).filter(Endpoint.id == endpoint_id,
                                             Endpoint.owner_id == user.id).first()
        if endpoint is None:
            raise HTTPException(404, 'Endpoint not found')
        target = db.get(ReliabilityTarget, endpoint_id)
        if target is None:
            target = ReliabilityTarget(endpoint_id=endpoint_id)
            db.add(target)
        target.target_basis_points = update.target_basis_points
        db.commit()
    return {'endpoint_id': endpoint_id, 'target_basis_points': update.target_basis_points}


@router.get('/reliability/summary')
def reliability_summary(days: int = Query(7, ge=1, le=90),
                        db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days)
    endpoints = db.query(Endpoint, ReliabilityTarget.target_basis_points).outerjoin(
        ReliabilityTarget, ReliabilityTarget.endpoint_id == Endpoint.id
    ).filter(Endpoint.owner_id == user.id).order_by(Endpoint.name, Endpoint.id).all()

    counts = {endpoint_id: (int(total), int(successful or 0))
              for endpoint_id, total, successful in db.query(
                  MonitoringResult.endpoint_id, func.count(MonitoringResult.id),
                  func.sum(case((MonitoringResult.is_available.is_(True), 1), else_=0))
              ).join(Endpoint, MonitoringResult.endpoint_id == Endpoint.id).filter(
                  Endpoint.owner_id == user.id, MonitoringResult.checked_at >= start,
                  MonitoringResult.checked_at <= end
              ).group_by(MonitoringResult.endpoint_id).all()}

    spans = {}
    incidents = db.query(Incident).join(Endpoint, Incident.endpoint_id == Endpoint.id).filter(
        Endpoint.owner_id == user.id, Incident.opened_at <= end,
        or_(Incident.resolved_at.is_(None), Incident.resolved_at >= start)
    ).all()
    for incident in incidents:
        stats = spans.setdefault(incident.endpoint_id, {'observed_incident_seconds': 0.0,
                                                        'open_incidents': 0, 'resolved_incidents': 0})
        stats['observed_incident_seconds'] += incident_overlap_seconds(
            incident.opened_at, incident.resolved_at, start, end)
        key = 'open_incidents' if incident.resolved_at is None else 'resolved_incidents'
        stats[key] += 1

    services = []
    for endpoint, target in endpoints:
        total, successful = counts.get(endpoint.id, (0, 0))
        entry = {'endpoint_id': endpoint.id, 'name': endpoint.name, 'is_active': endpoint.is_active,
                 **check_reliability(total, successful, target if target is not None else DEFAULT_TARGET_BPS),
                 **spans.get(endpoint.id, {'observed_incident_seconds': 0.0,
                                          'open_incidents': 0, 'resolved_incidents': 0})}
        entry['observed_incident_seconds'] = round(entry['observed_incident_seconds'], 1)
        services.append(entry)
    return {'window_days': days, 'window_start': start, 'window_end': end,
            'measurement': 'observed_check_success', 'services': services}
