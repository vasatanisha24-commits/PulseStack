from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database import Base
from app.models import Endpoint,StatusPage,StatusPageService,User
from app.incidents import delete_endpoint_with_history
from app.public_status import new_slug


def test_deleting_endpoint_removes_public_selection():
    engine=create_engine('sqlite:///:memory:')
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            user=User(email='page@example.com',display_name='Page',password_hash='unused')
            db.add(user);db.flush()
            endpoint=Endpoint(owner_id=user.id,name='Example',url='https://example.com/')
            db.add(endpoint);db.flush()
            owner_id,endpoint_id=user.id,endpoint.id
            db.add(StatusPage(owner_id=owner_id,slug=new_slug(),title='Service status'))
            db.flush()
            db.add(StatusPageService(owner_id=owner_id,endpoint_id=endpoint_id,label='Public label'))
            db.commit()
            assert delete_endpoint_with_history(db,endpoint_id)
            assert db.get(StatusPageService,(owner_id,endpoint_id)) is None
            assert db.get(StatusPage,owner_id) is not None
    finally:engine.dispose()
