from datetime import datetime, timedelta, timezone
import jwt
import pytest
from app.auth import (hash_password, verify_password, create_access_token,
                      decode_access_token, get_jwt_secret, TOKEN_ISSUER, TOKEN_AUDIENCE)

def test_password_hashing():
    hashed = hash_password("local-test-password")
    assert hashed != "local-test-password"
    assert verify_password("local-test-password", hashed)
    assert not verify_password("wrong-password", hashed)

def test_unique_salts():
    assert hash_password("local-test-password") != hash_password("local-test-password")

def test_token_round_trip():
    assert decode_access_token(create_access_token(42)) == 42

def test_expired_token():
    now = datetime.now(timezone.utc)
    token = jwt.encode({"sub":"42", "iss":TOKEN_ISSUER, "aud":TOKEN_AUDIENCE,
                        "iat":now-timedelta(hours=1), "exp":now-timedelta(minutes=1)},
                       get_jwt_secret(), algorithm="HS256")
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)

def test_wrong_signing_key():
    now = datetime.now(timezone.utc)
    token = jwt.encode({"sub":"42", "iss":TOKEN_ISSUER,"aud":TOKEN_AUDIENCE,
                        "iat":now,"exp":now+timedelta(minutes=30)},
                       "different-test-key-used-for-negative-tests",algorithm="HS256")
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)
