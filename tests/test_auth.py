from backend.models.users_model import User
from backend.models.email_model import EmailVerificationToken
from unittest.mock import AsyncMock, patch
from backend.core.security import hash_password
from backend.core.verification_token import generate_verification_token, hash_verification_token, get_token_expiry
from datetime import timezone, datetime, timedelta
from backend.utils.jwt_util import create_access_token, decode_access_token
from backend.utils.protected_routes import get_current_user
import pytest
from fastapi import HTTPException
import jwt
from backend.config.jwt_config import (JWT_SECRET_KEY,
    JWT_ALGORITHM)




def test_register_user(client, db_session):

    with patch("backend.routes.auth.send_mail", new_callable=AsyncMock) as mock_send:
           response = client.post("/auth/register", json={
              "email": "devl0@yahoo.com",
              "password": "hello123" 
           })

    assert response.status_code == 200

    user_data = response.json()

    user = db_session.query(User).filter(User.id == user_data["id"]).first()

    assert user is not None

    assert user.email == "devl0@yahoo.com"
    assert user.hashed_password != "hello123"
    assert user.is_verified == False

    token = db_session.query(EmailVerificationToken).filter(EmailVerificationToken.user_id == user.id).first()
    assert token.token_hash is not None
    assert len(token.token_hash) == 64
    assert token.used_at is None

    mock_send.assert_awaited_once()

    mock_send.assert_awaited_once_with(
        "devl0@yahoo.com",
        mock_send.await_args.args[1]
    )


def test_duplicate_email_register(client):

    with patch("backend.routes.auth.send_mail", new_callable=AsyncMock) as mock_send:
                      response = client.post("/auth/register", json={
                         "email": "devl0@yahoo.com",
                         "password": "hello123" 
                      })

                      assert response.status_code == 200

                      response = client.post("/auth/register", json={
                             "email": "devl0@yahoo.com",
                             "password": "hello123" 
                          })

                      assert response.status_code == 409
                      mock_send.assert_awaited_once()


def test_invalid_email_register(client):
        response = client.post("/auth/register", json={
                                         "email": "devl0@yahoocom",
                                         "password": "hello123" })
        
        assert response.status_code == 422

def test_register_missing_email(client):
        response = client.post("/auth/register", json={"password": "hello123"})
        
        assert response.status_code == 422
    
def test_register_missing_password(client):
        response = client.post("/auth/register", json={"email": "devl0@yahoocom"})
        
        assert response.status_code == 422

def test_register_empty_fields(client):
        response = client.post("/auth/register", json={})
        
        assert response.status_code == 422
    
def test_register_missing_password(client):
        response = client.post("/auth/register", json={"email": "devl0@yahoocom"})
        
        assert response.status_code == 422

def test_register_empty_fields(client):
        response = client.post("/auth/register", json={})
        
        assert response.status_code == 422

def test_short_password(client):
                
    response = client.post("/auth/register", json={
                                 "email": "devl0@yahoo.com",
                                 "password": "hello" 
                              })
    assert response.status_code == 422

def test_verify_email_success(client, db_session):

       user = User (
               email = "devl0@yahoo.com",
               hashed_password = hash_password("hello123"),
               is_verified = False
       )

       db_session.add(user)
       db_session.commit()
       db_session.refresh(user)

       raw_token = generate_verification_token()
       hashed_token = hash_verification_token(raw_token)

       new_token = EmailVerificationToken(
               user_id = user.id,
               token_hash = hashed_token,
               created_at = datetime.now(timezone.utc),
               expires_at = get_token_expiry(),
               used_at = None
       )

       db_session.add(new_token)
       db_session.commit()
       db_session.refresh(new_token)


       response = client.post(f"/auth/verify-email/{raw_token}")

       assert response.status_code == 200
       db_session.refresh(user)
       db_session.refresh(new_token)

       assert user.is_verified is True
       assert new_token.used_at is not None


def test_verify_email_invalid_token(client):
        raw_token ="sdfl"

        response = client.post(f"/auth/verify-email/{raw_token}")
        
        assert response.status_code == 400

def test_expired_verification_token(client, db_session):
        user = User (
                       email = "devl0@yahoo.com",
                       hashed_password = hash_password("hello123"),
                       is_verified = False
               )
        
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        
        raw_token = generate_verification_token()
        hashed_token = hash_verification_token(raw_token)
        
        new_token = EmailVerificationToken(
                       user_id = user.id,
                       token_hash = hashed_token,
                       created_at = datetime.now(timezone.utc),
                       expires_at = datetime.now(timezone.utc) - timedelta(minutes=5),
                       used_at = None
               )
        
        db_session.add(new_token)
        db_session.commit()
        db_session.refresh(new_token)

        response = client.post(f"/auth/verify-email/{raw_token}")

        assert response.status_code == 400

        db_session.refresh(user)
        assert user.is_verified is False


def test_verify_email_already_used_token(client, db_session):
        user = User (
                               email = "devl0@yahoo.com",
                               hashed_password = hash_password("hello123"),
                               is_verified = False
                       )
                
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
                
        raw_token = generate_verification_token()
        hashed_token = hash_verification_token(raw_token)
                
        new_token = EmailVerificationToken(
                               user_id = user.id,
                               token_hash = hashed_token,
                               created_at = datetime.now(timezone.utc),
                               expires_at = get_token_expiry(),
                               used_at = datetime.now(timezone.utc)
                       )
                
        db_session.add(new_token)
        db_session.commit()
        db_session.refresh(new_token)
        
        response = client.post(f"/auth/verify-email/{raw_token}")
        
        assert response.status_code == 400
        db_session.refresh(user)
        assert user.is_verified is False

def test_register_user_and_verification(client, db_session):
    with patch("backend.routes.auth.send_mail", new_callable=AsyncMock) as mock_send:
               response = client.post("/auth/register", json={
                  "email": "devl0@yahoo.com",
                  "password": "hello123" 
               })
    
    assert response.status_code == 200
    
    user_data = response.json()
    
    user = db_session.query(User).filter(User.id == user_data["id"]).first()
    
    assert user is not None
    assert user.is_verified == False
    
    token = db_session.query(EmailVerificationToken).filter(EmailVerificationToken.user_id == user.id).first()
    assert token.token_hash is not None
    assert token.used_at is None
    
    mock_send.assert_awaited_once()
    
    mock_send.assert_awaited_once_with(
            "devl0@yahoo.com",
            mock_send.await_args.args[1]
        )
    raw_token = mock_send.await_args.args[1]

    response = client.post(f"/auth/verify-email/{raw_token}")
    
    assert response.status_code == 200
    
    db_session.refresh(user)

    assert user.is_verified is True

def test_resend_verification_success(client, db_session):
    user = User (
                            email = "devl0@yahoo.com",
                            hashed_password = hash_password("hello123"),
                            is_verified = False
                    )
             
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    raw_token = generate_verification_token()
    hashed_token = hash_verification_token(raw_token)
            
    new_token = EmailVerificationToken(
                           user_id = user.id,
                           token_hash = hashed_token,
                           created_at = datetime.now(timezone.utc),
                           expires_at = get_token_expiry(),
                           used_at = None
                   )
            
    db_session.add(new_token)
    db_session.commit()
    db_session.refresh(new_token)

    with patch("backend.routes.auth.send_mail", new_callable=AsyncMock) as mock_send:
                          response = client.post(f"/auth/resend-verification", params={"email": user.email})
    
                          assert response.status_code == 200
    
    
    mock_send.assert_awaited_once()

    db_session.refresh(new_token)
    assert new_token.used_at is not None

    tokens = db_session.query(EmailVerificationToken).filter(EmailVerificationToken.user_id == user.id).all()

    assert len(tokens) == 2


    new_tokens = [token for token in tokens if token.used_at is None ]

    assert len(new_tokens) == 1

    mock_send.assert_awaited_once_with(
            user.email,
            mock_send.await_args.args[1]
    )
  
def test_resend_verification_user_not_found(client):
            with patch("backend.routes.auth.send_mail", new_callable=AsyncMock) as mock_send:
                 response = client.post(f"/auth/resend-verification", params={"email": "xyz@gmail.com"})
               
                 assert response.status_code == 404
                 mock_send.assert_not_awaited()        

def test_resend_verification_already_verified(client, db_session):
    user = User (email = "devl0@yahoo.com",
                hashed_password = hash_password("hello123"),
                is_verified = True)
                 
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    with patch("backend.routes.auth.send_mail", new_callable=AsyncMock) as mock_send:
                     response = client.post(f"/auth/resend-verification", params={"email":user.email})
                
                     assert response.status_code == 400
                     mock_send.assert_not_awaited()   

def test_resend_verification_missing_email(client):
    
    response = client.post(f"/auth/resend-verification")                
    assert response.status_code == 422

def test_login(client, db_session):
     user = User (email = "devl0@yahoo.com",
                    hashed_password = hash_password("hello123"),
                    is_verified = True)
                     
     db_session.add(user)
     db_session.commit()
     db_session.refresh(user) 

     response = client.post("/auth/login", data={"username": user.email, "password": "hello123"})

     assert response.status_code == 200

     user_data = response.json()

     assert user_data["access_token"]

     assert user_data["token_type"] == "bearer"

     decoded = decode_access_token(user_data["access_token"])
     assert decoded["sub"] == str(user.id)

def test_login_wrong_password(client, db_session):
     user = User (email = "devl0@yahoo.com",
                    hashed_password = hash_password("hello123"),
                    is_verified = True)
                     
     db_session.add(user)
     db_session.commit()
     db_session.refresh(user) 

     response = client.post("/auth/login", data={"username": user.email, "password": "hellogygyg"})
     print(response.json())
     assert response.status_code == 401
     assert response.json()["detail"] == "Unauthorized. Incorrect password or email."

def test_login_wrong_email(client):
     
     response = client.post("/auth/login", data={"username": "xyz@gmail.com", "password": "hello123"})

     assert response.status_code == 401
     assert response.json()["detail"] == "Unauthorized. Incorrect password or email."

def test_login_missing_email(client):

     response = client.post("/auth/login", data={"username": "", "password": "hello"})

     assert response.status_code == 422

def test_login_missing_password(client):

     response = client.post("/auth/login", data={"username": "abc@gmail.com", "password": ""})

     assert response.status_code == 422

def test_login_empty_fields(client):

     response = client.post("/auth/login", data={})

     assert response.status_code == 422

def test_login_unverified_user(client, db_session):
    user = User (email = "devl0@yahoo.com",
                        hashed_password = hash_password("hello123"),
                        is_verified = False)
                         
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user) 
    
    response = client.post("/auth/login", data={"username": user.email, "password": "hello123"})
    
    assert response.status_code == 400

    assert response.json()["detail"] == "Verify your email first."
    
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