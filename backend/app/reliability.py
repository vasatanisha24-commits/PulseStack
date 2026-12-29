"""Observed check reliability, deliberately not an estimate of time-based uptime."""
from datetime import timezone

DEFAULT_TARGET_BPS = 9990
MIN_TARGET_BPS = 9000


def check_reliability(total, successful, target_bps=DEFAULT_TARGET_BPS):
    if not isinstance(total, int) or not isinstance(successful, int) or not 0 <= successful <= total:
        raise ValueError("Invalid check counts")
    if not isinstance(target_bps, int) or not MIN_TARGET_BPS <= target_bps <= 10000:
        raise ValueError("Target must be between 90% and 100%")
    failures = total - successful
    allowed = total * (10000 - target_bps) // 10000
    return {
        "sample_count": total,
        "successful_checks": successful,
        "failed_checks": failures,
        "target_basis_points": target_bps,
        "success_rate": round(successful * 100 / total, 6) if total else None,
        "status": ("no_data" if not total else "meeting_target"
                   if successful * 10000 >= total * target_bps else "below_target"),
        "allowed_failed_checks": allowed,
        "excess_failed_checks": max(0, failures - allowed),
        "low_sample_count": total < 20,
    }


def as_utc(value):
    # SQLite returns naive UTC datetimes even for timezone-aware columns.
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def incident_overlap_seconds(opened_at, resolved_at, start, end):
    """Clip observed incident spans to the selected report window."""
    start, end = as_utc(start), as_utc(end)
    if start > end:
        raise ValueError("Invalid reporting window")
    opened = as_utc(opened_at)
    resolved = as_utc(resolved_at) if resolved_at is not None else end
    return max(0.0, (min(resolved, end) - max(opened, start)).total_seconds())
