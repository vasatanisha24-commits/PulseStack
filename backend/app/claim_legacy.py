"""Local administrative migration: claim only unowned legacy endpoints."""
import argparse
from .database import SessionLocal
from .models import User, Endpoint
from .schema import initialize_database

def assign_unowned(db, email):
    user = db.query(User).filter(User.email == email.strip().lower(), User.is_active.is_(True)).first()
    if user is None:
        raise ValueError("No active account with that email")
    count = db.query(Endpoint).filter(Endpoint.owner_id.is_(None)).update(
        {Endpoint.owner_id: user.id}, synchronize_session=False)
    db.commit()
    return count

def main():
    parser = argparse.ArgumentParser(description="Claim unowned legacy local monitoring records")
    parser.add_argument("--email", required=True)
    parser.add_argument("--confirm", action="store_true", help="Confirm all unowned endpoints belong to this account")
    args = parser.parse_args()
    if not args.confirm:
        parser.error("Stop the backend and pass --confirm to assign the legacy data")
    initialize_database()
    with SessionLocal() as db:
        count = assign_unowned(db,args.email)
        print(f"Assigned {count} previously unowned endpoints. Existing owned endpoints were not changed.")

if __name__ == "__main__":
    main()
