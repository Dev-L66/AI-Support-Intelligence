from backend.models.users_model import User
from backend.models.email_model import EmailVerificationToken
from unittest.mock import AsyncMock, patch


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