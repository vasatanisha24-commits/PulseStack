from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database import Base
from app.models import User, Endpoint
from app.claim_legacy import assign_unowned

def test_claim_never_reassigns_owned_endpoints():
    engine=create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add_all([User(id=1, email="first@example.com",display_name="First",password_hash="unused"),
                    User(id=2, email="second@example.com",display_name="Second",password_hash="unused")])
        db.commit()
        db.add_all([Endpoint(name="Legacy",url="https://example.com"),
                    Endpoint(name="Owned",url="https://example.com",owner_id=2)])
        db.commit()
        assert assign_unowned(db,"first@example.com") == 1
        assert db.query(Endpoint).filter(Endpoint.name == "Legacy").one().owner_id == 1
        assert db.query(Endpoint).filter(Endpoint.name == "Owned").one().owner_id == 2
        assert assign_unowned(db,"first@example.com") == 0
    engine.dispose()
