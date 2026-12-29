from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .database import get_db
from .models import Endpoint, Incident, User
from .auth import get_current_user

incident_router = APIRouter(
    prefix="/api/incidents",
    tags=["Incidents"]
)


def as_utc(value):
    if value is None:
        return None

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


@incident_router.get("/")
def list_incidents(
    status: Literal["all", "open", "resolved"] = "all",
    limit: int = Query(default=100, ge=1, le=200),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query = (
        db.query(Incident, Endpoint.name)
        .join(
            Endpoint,
            Endpoint.id == Incident.endpoint_id
        )
    )

    query = query.filter(Endpoint.owner_id == user.id)

    if status == "open":
        query = query.filter(
            Incident.resolved_at.is_(None)
        )

    elif status == "resolved":
        query = query.filter(
            Incident.resolved_at.is_not(None)
        )

    rows = query.order_by(
        Incident.resolved_at.is_not(None).asc(),
        Incident.opened_at.desc()
    ).limit(limit).all()

    response = []

    now = datetime.now(timezone.utc)

    for incident, endpoint_name in rows:
        opened = as_utc(incident.opened_at)
        resolved = as_utc(incident.resolved_at)

        duration = (
            (resolved or now) - opened
        ).total_seconds()

        response.append({
            "id": incident.id,
            "endpoint_id": incident.endpoint_id,
            "endpoint_name": endpoint_name,
            "status": "resolved" if resolved else "open",
            "opened_at": opened,
            "resolved_at": resolved,
            "last_failure_at": as_utc(
                incident.last_failure_at
            ),
            "failure_count": incident.failure_count,
            "last_status_code": incident.last_status_code,
            "last_error": incident.last_error,
            "duration_seconds": max(0, int(duration))
        })

    return response
