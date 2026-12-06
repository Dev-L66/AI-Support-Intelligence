from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from backend.config.database import get_db
from backend.schemas.auth_schema import RegisterRequest, UserResponse
from backend.models.users_model import User
from backend.core.security import hash_password 
from backend.core.verification_token import generate_verification_token, hash_verification_token, get_token_expiry
from backend.models.email_model import EmailVerificationToken
from datetime import datetime,timezone
from backend.utils.mail import send_mail

router = APIRouter()


@router.post("/auth/register",response_model=UserResponse )
async def register_user(payload: RegisterRequest, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == payload.email).first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Email already registered.")
    
    hashed_password = hash_password(payload.password)
    token = generate_verification_token()
    hashed_token = hash_verification_token(token)
    new_user = User(email=payload.email, hashed_password=hashed_password)
    new_token = EmailVerificationToken(token_hash = hashed_token, created_at=datetime.now(timezone.utc), expires_at=get_token_expiry(), user = new_user)   
    db.add(new_user)
    db.add(new_token)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code = 409, detail = "Email already registered.")
    db.refresh(new_user)
    await send_mail(new_user.email, token)
    return new_user

@router.post("/auth/verify-email/{token}")
def verify_email(token: str, db: Session = Depends(get_db)):
    hashed_token = hash_verification_token(token)
    db_token = db.query(EmailVerificationToken).filter(EmailVerificationToken.token_hash == hashed_token).first()

    if not db_token:
        raise HTTPException(status_code=400, detail="Invalid verification token")

    if db_token.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Verification token expired")

    if db_token.used_at is not None:
       raise HTTPException(status_code=400, detail="Verification token already used.")
       
    db_token.user.is_verfied = True
    db_token.used_at = datetime.now(timezone.utc)

    db.commit()
        
