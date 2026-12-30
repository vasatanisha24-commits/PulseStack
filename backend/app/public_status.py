"""Public status page tokens and observed-state summary."""
import re
import secrets


def new_slug():
    return secrets.token_urlsafe(24)


def valid_slug(value):
    return isinstance(value,str) and re.fullmatch(r'[A-Za-z0-9_-]{32}',value) is not None


def overall_state(states):
    states=list(states)
    if not states:return 'unknown'
    if 'unavailable' in states:return 'degraded'
    if all(state=='operational' for state in states):return 'operational'
    if all(state=='paused' for state in states):return 'paused'
    return 'unknown'
