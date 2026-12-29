import os
import secrets
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from .database import get_db
from .models import User

ALGORITHM = "HS256"
TOKEN_ISSUER = "pulsestack"
TOKEN_AUDIENCE = "pulsestack-api"
TOKEN_LIFETIME_SECONDS = 1800
password_hasher = PasswordHash.recommended()
DUMMY_HASH = password_hasher.hash(secrets.token_urlsafe(32))
security = HTTPBearer(auto_error=False)

def get_jwt_secret():
    secret = os.getenv("PULSESTACK_JWT_SECRET", "")
    if len(secret.encode("utf-8")) < 32:
        raise RuntimeError("Configure a secure PULSESTACK_JWT_SECRET")
    return secret

def hash_password(password):
    return password_hasher.hash(password)

def verify_password(password, hashed):
    return password_hasher.verify(password, hashed)

def create_access_token(user_id):
    now = datetime.now(timezone.utc)
    return jwt.encode({
        "sub": str(user_id), "iss": TOKEN_ISSUER, "aud": TOKEN_AUDIENCE,
        "iat": now, "exp": now + timedelta(seconds=TOKEN_LIFETIME_SECONDS)
    }, get_jwt_secret(), algorithm=ALGORITHM)

def decode_access_token(token):
    payload = jwt.decode(token, get_jwt_secret(), algorithms=[ALGORITHM],
        issuer=TOKEN_ISSUER, audience=TOKEN_AUDIENCE,
        options={"require": ["sub", "iat", "exp", "iss", "aud"]})
    user_id = int(payload["sub"])
    if user_id <= 0:
        raise ValueError("Invalid user identifier")
    return user_id

def unauthorized():
    return HTTPException(status_code=401, detail="Invalid or expired authentication",
                         headers={"WWW-Authenticate": "Bearer"})

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(security),
                     db: Session = Depends(get_db)):
    if credentials is None:
        raise unauthorized()
    try:
        user_id = decode_access_token(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized()
    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise unauthorized()
    return user
