from backend.models.users_model import User
from backend.models.tickets_model import Ticket
from backend.core.security import hash_password
from datetime import timezone, datetime, timedelta
from backend.utils.jwt_util import create_access_token
from backend.utils.protected_routes import get_current_user
import pytest
from fastapi import HTTPException
import jwt
from backend.config.jwt_config import (JWT_SECRET_KEY,JWT_ALGORITHM)


    
def test_get_current_user(db_session):
    user = User (email = "devl0@yahoo.com",
                            hashed_password = hash_password("hello123"),
                            is_verified = True)
                             
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    access_token = create_access_token(user.id)
    current_user = get_current_user(access_token, db_session)

    assert current_user.id == user.id

def test_get_current_user_invalid_token(db_session):
    access_token = "invalid-token"

    with pytest.raises(HTTPException) as exc:
        get_current_user(access_token, db_session)

    assert exc.value.status_code == 401
  
def test_get_current_user_deleted_user(db_session):
    access_token = create_access_token(0)
    with pytest.raises(HTTPException) as exc:
         current_user = get_current_user(access_token, db_session)
    
    assert exc.value.status_code == 401

def test_get_current_user_expired_token(db_session):
    expire = datetime.now(timezone.utc) - timedelta(minutes=5)
    
    to_encode = {
            "sub": str(1),
            "exp": expire
        }
    
    encoded_jwt = jwt.encode(
            to_encode,
            JWT_SECRET_KEY,
            algorithm = JWT_ALGORITHM
        )
    with pytest.raises(HTTPException) as exc:
        current_user = get_current_user(encoded_jwt, db_session)
    
    assert exc.value.status_code == 401

def test_get_current_user_invalid_subject(db_session):
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)

    to_encode = {
        "sub": "abc",
        "exp": expire
    }

    encoded_jwt = jwt.encode(
        to_encode,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(encoded_jwt, db_session)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid authentication credentials."

def test_get_current_user_negative_subject(db_session):
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)

    to_encode = {
        "sub": -1,
        "exp": expire
    }

    encoded_jwt = jwt.encode(
        to_encode,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(encoded_jwt, db_session)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid access token."

def test_get_current_user_missing_expiry_access_token(db_session):
    
    to_encode = {
        "sub": 1,
    }

    encoded_jwt = jwt.encode(
        to_encode,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(encoded_jwt, db_session)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid access token."

def test_get_current_user_missing_subject(db_session):
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)

    to_encode = {
        "exp": expire
    }

    encoded_jwt = jwt.encode(
        to_encode,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(encoded_jwt, db_session)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid access token."