"""Observed service status. No topology dependency inference."""
from math import isfinite


def service_state(active, last_available):
    if not active:
        return 'paused'
    if last_available is None:
        return 'pending'
    return 'operational' if last_available else 'unavailable'


def valid_latency(value):
    return value if value is not None and isfinite(value) and value >= 0 else None
