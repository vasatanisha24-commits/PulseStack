from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .database import get_db
from .models import User
from .auth_schemas import UserRegister, UserLogin, UserResponse, TokenResponse
from .auth import (hash_password, verify_password, create_access_token, get_current_user,
                   DUMMY_HASH, TOKEN_LIFETIME_SECONDS)

auth_router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@auth_router.post("/register", response_model=UserResponse, status_code=201)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    user = User(email=str(payload.email).lower(), display_name=payload.display_name,
                password_hash=hash_password(payload.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Unable to register this account")
    db.refresh(user)
    return user

@auth_router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == str(payload.email).lower()).first()
    valid = verify_password(payload.password, user.password_hash if user else DUMMY_HASH)
    if user is None or not valid or not user.is_active:
        raise HTTPException(401, "Invalid email or password", headers={"WWW-Authenticate":"Bearer"})
    return {"access_token": create_access_token(user.id), "token_type":"bearer",
            "expires_in": TOKEN_LIFETIME_SECONDS}

@auth_router.get("/me", response_model=UserResponse)
def profile(user: User = Depends(get_current_user)):
    return user
