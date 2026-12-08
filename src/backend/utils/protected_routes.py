from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from backend.config.database import get_db
from backend.utils.jwt_util import decode_access_token
from backend.models.users_model import User

oauth2_scheme =  OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = decode_access_token(token)
    
    user_id = payload.get("sub")
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials.",
            headers={"WWW-Authenticate": "Bearer"}
        )
    if not user_id:
            raise HTTPException(status_code=401,  detail="Invalid authentication credentials.",
            headers={"WWW-Authenticate": "Bearer"})

    user = db.query(User).filter(User.id == user_id ).first()

    if not user:
            raise HTTPException(status_code=401,  detail="Invalid authentication credentials.",
                headers={"WWW-Authenticate": "Bearer"})

    return user

    



