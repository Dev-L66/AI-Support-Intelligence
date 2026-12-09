from backend.models.users_model import User
from backend.core.security import hash_password
from backend.utils.jwt_util import decode_access_token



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
     assert "exp" in decoded
     assert decoded["sub"] == str(user.id)

def test_login_wrong_password(client, db_session):
     user = User (email = "devl0@yahoo.com",
                    hashed_password = hash_password("hello123"),
                    is_verified = True)
                     
     db_session.add(user)
     db_session.commit()
     db_session.refresh(user) 

     response = client.post("/auth/login", data={"username": user.email, "password": "hellogygyg"})
    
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