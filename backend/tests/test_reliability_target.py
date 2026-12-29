from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database import Base
from app.models import Endpoint, ReliabilityTarget, User
from app.incidents import delete_endpoint_with_history


def test_target_persists_and_is_removed_with_endpoint():
    engine = create_engine('sqlite:///:memory:')
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            user = User(email='target@example.com', display_name='Target', password_hash='unused', is_active=True)
            db.add(user)
            db.flush()
            endpoint = Endpoint(owner_id=user.id, name='Example', url='https://example.com/', method='GET')
            db.add(endpoint)
            db.flush()
            endpoint_id = endpoint.id
            db.add(ReliabilityTarget(endpoint_id=endpoint_id, target_basis_points=9800))
            db.commit()
        with Session(engine) as db:
            assert db.get(ReliabilityTarget, endpoint_id).target_basis_points == 9800
            assert delete_endpoint_with_history(db, endpoint_id) is True
            assert db.get(ReliabilityTarget, endpoint_id) is None
            assert db.get(Endpoint, endpoint_id) is None
    finally:
        engine.dispose()
