from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from .auth import get_current_user
from .database import get_db
from .models import Endpoint, Incident, MonitoringResult, User
from .reliability import as_utc
from .topology import service_state, valid_latency

router = APIRouter(tags=['Infrastructure'])


def stamp(value):
    return as_utc(value).isoformat() if value else None


@router.get('/topology/snapshot')
def topology_snapshot(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    ranked = db.query(
        MonitoringResult.endpoint_id.label('endpoint_id'),
        MonitoringResult.id.label('check_id'),
        MonitoringResult.is_available.label('available'),
        MonitoringResult.status_code.label('status_code'),
        MonitoringResult.response_time.label('response_time'),
        MonitoringResult.checked_at.label('checked_at'),
        func.row_number().over(partition_by=MonitoringResult.endpoint_id,
                               order_by=(MonitoringResult.checked_at.desc(), MonitoringResult.id.desc())).label('position')
    ).join(Endpoint, MonitoringResult.endpoint_id == Endpoint.id).filter(Endpoint.owner_id == user.id).subquery()
    rows = db.query(Endpoint, ranked.c.check_id, ranked.c.available, ranked.c.status_code,
                    ranked.c.response_time, ranked.c.checked_at).outerjoin(
        ranked, (ranked.c.endpoint_id == Endpoint.id) & (ranked.c.position == 1)
    ).filter(Endpoint.owner_id == user.id).order_by(Endpoint.name, Endpoint.id).all()
    nodes = []
    for e, check_id, available, code, latency, checked_at in rows:
        nodes.append({'id': e.id, 'name': e.name, 'url': e.url, 'method': e.method,
                      'is_active': e.is_active, 'status': service_state(e.is_active, available if check_id is not None else None),
                      'status_code': code, 'response_time': valid_latency(latency),
                      'checked_at': stamp(checked_at)})
    return {'nodes': nodes, 'measurement': 'latest_recorded_check'}
