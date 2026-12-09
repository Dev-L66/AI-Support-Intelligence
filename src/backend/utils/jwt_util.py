import jwt
from datetime import datetime, timezone, timedelta
from backend.config.jwt_config import (JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES)
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from fastapi import HTTPException

def create_access_token(user_id: int):
    expire = datetime.now(timezone.utc) + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode = {
        "sub": str(user_id),
        "exp": expire
    }

    encoded_jwt = jwt.encode(
        to_encode,
        JWT_SECRET_KEY,
        algorithm = JWT_ALGORITHM
    )
    return encoded_jwt



def decode_access_token(jwt_token: str):
    try:
        decoded_jwt = jwt.decode(jwt_token, JWT_SECRET_KEY, algorithms= [JWT_ALGORITHM], options={"require": ["sub", "exp"]})
        return decoded_jwt
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Access token expired.", headers={"WWW-Authenticate": "Bearer"})  
    except InvalidTokenError:
          raise HTTPException(status_code=401, detail="Invalid access token.", headers={"WWW-Authenticate": "Bearer"})


