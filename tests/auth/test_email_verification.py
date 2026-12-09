from backend.models.users_model import User
from backend.models.email_model import EmailVerificationToken
from unittest.mock import AsyncMock, patch
from backend.core.security import hash_password
from backend.core.verification_token import generate_verification_token, hash_verification_token, get_token_expiry
from datetime import timezone, datetime, timedelta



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

def test_resend_verification_email_failured(client, db_session):
    user = User (email = "devl0@yahoo.com",
                hashed_password = hash_password("hello123"),
                is_verified = False)
                 
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    old_token = EmailVerificationToken(
            user_id = user.id,
            token_hash = hash_verification_token("old-token"),
            created_at = datetime.now(timezone.utc),
            expires_at = get_token_expiry(),
            used_at = None
    )

    db_session.add(old_token)
    db_session.commit()

    with patch("backend.routes.auth.send_mail", new_callable=AsyncMock) as mock_send:
                     mock_send.side_effect = Exception("Email service unavailable")
                     response = client.post(f"/auth/resend-verification", params={"email":user.email})
                
                     assert response.status_code == 500
                     mock_send.assert_awaited_once()

                     assert old_token.used_at is None

                     tokens = db_session.query(EmailVerificationToken).filter(EmailVerificationToken.user_id == user.id).all()

                     assert len(tokens) == 1