from sqlalchemy import create_engine, inspect, text
from app.schema import initialize_database

def test_additive_sqlite_migration_preserves_legacy_rows():
    engine=create_engine("sqlite://")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE endpoints (id INTEGER PRIMARY KEY, name VARCHAR(100))"))
        conn.execute(text("INSERT INTO endpoints (id,name) VALUES (1,'legacy')"))
    initialize_database(engine)
    assert "owner_id" in {c["name"] for c in inspect(engine).get_columns("endpoints")}
    with engine.connect() as conn:
        row=conn.execute(text("SELECT name,owner_id FROM endpoints WHERE id=1")).one()
        assert row[0] == "legacy" and row[1] is None
    initialize_database(engine)
    engine.dispose()
