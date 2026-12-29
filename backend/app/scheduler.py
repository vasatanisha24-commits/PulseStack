from .incidents import persist_check
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, or_

from .database import SessionLocal
from .models import Endpoint, MonitoringResult, User
from .monitor import check_endpoint

logger = logging.getLogger(__name__)


def run_due_checks(
    interval_seconds=120,
    batch_size=10,
    session_factory=SessionLocal,
    checker=check_endpoint,
    now=None,
    stop_event=None
):
    current_time = now or datetime.now(timezone.utc)

    interval_seconds = max(60, int(interval_seconds))
    batch_size = min(20, max(1, int(batch_size)))

    cutoff = current_time - timedelta(
        seconds=interval_seconds
    )

    with session_factory() as db:
        latest = (
            db.query(
                MonitoringResult.endpoint_id,
                func.max(
                    MonitoringResult.checked_at
                ).label("last_checked")
            )
            .group_by(MonitoringResult.endpoint_id)
            .subquery()
        )

        due = (
            db.query(Endpoint.id)
            .outerjoin(
                latest,
                Endpoint.id == latest.c.endpoint_id
            )
            .join(User, User.id == Endpoint.owner_id)
            .filter(
                Endpoint.is_active.is_(True),
                User.is_active.is_(True),
                or_(
                    latest.c.last_checked.is_(None),
                    latest.c.last_checked <= cutoff
                )
            )
            .order_by(
                latest.c.last_checked.asc().nullsfirst(),
                Endpoint.id.asc()
            )
            .limit(batch_size)
            .all()
        )

        endpoint_ids = [row[0] for row in due]

    completed = 0

    for endpoint_id in endpoint_ids:

        if stop_event and stop_event.is_set():
            break

        try:
            with session_factory() as db:
                endpoint = db.get(Endpoint, endpoint_id)

                if not endpoint or not endpoint.is_active:
                    continue

                url = endpoint.url
                method = endpoint.method

            result = checker(url, method)

            with session_factory() as db:
                endpoint = db.get(Endpoint, endpoint_id)

                if (
                    not endpoint
                    or not endpoint.is_active
                    or endpoint.url != url
                    or endpoint.method != method
                ):
                    continue

                record = persist_check(
                    db, endpoint_id, result
                )

                if record is not None:
                    completed += 1

        except ValueError:
            logger.warning(
                "Monitoring target rejected for endpoint %s",
                endpoint_id
            )

        except Exception:
            logger.exception(
                "Scheduled check failed for endpoint %s",
                endpoint_id
            )

    return completed
