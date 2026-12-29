import os
import secrets

os.environ["MONITORING_ENABLED"] = "false"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["PULSESTACK_JWT_SECRET"] = secrets.token_urlsafe(48)
