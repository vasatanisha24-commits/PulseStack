from sqlalchemy import inspect, text
from .database import Base, engine
from . import models

def initialize_database(bind=engine):
    # Additive migration for the original local SQLite schema. No rows are dropped.
    Base.metadata.create_all(bind=bind)
    columns = {col["name"] for col in inspect(bind).get_columns("endpoints")}
    if "owner_id" not in columns:
        if bind.dialect.name != "sqlite":
            raise RuntimeError("Legacy non-SQLite schema requires an explicit migration")
        with bind.begin() as connection:
            connection.execute(text("ALTER TABLE endpoints ADD COLUMN owner_id INTEGER REFERENCES users(id)"))
            connection.execute(text("CREATE INDEX IF NOT EXISTS ix_endpoints_owner_id ON endpoints(owner_id)"))
