from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from backend.config.database import get_db
from backend.schemas.auth_schema import RegisterRequest, UserResponse, LoginRequest
from backend.schemas.email_schema import EmailSchema
from pydantic import EmailStr
from backend.models.users_model import User
from backend.core.security import hash_password, verify_password
from backend.core.verification_token import generate_verification_token, hash_verification_token, get_token_expiry
from backend.models.email_model import EmailVerificationToken
from datetime import datetime,timezone
from backend.utils.mail import send_mail
from backend.utils.jwt_util import create_access_token
from backend.schemas.access_token_schema import TokenResponse
from fastapi.security import OAuth2PasswordRequestForm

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
    try:
        await send_mail(new_user.email, token)
    except Exception:
        raise HTTPException(status_code=503,detail="Account created, but verification email could not be sent. Please request another verification email.")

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
       
    db_token.user.is_verified = True
    db_token.used_at = datetime.now(timezone.utc)

    db.commit()
    return {"message": "Email verified successfully."}


@router.post("/auth/resend-verification")
async def resend_verification(email:EmailStr, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    if user.is_verified:
        raise HTTPException(status_code=400, detail="User already verified.")

    old_tokens = db.query(EmailVerificationToken).filter(EmailVerificationToken.user_id == user.id, EmailVerificationToken.used_at.is_(None)).all()

    for old_token in old_tokens:
        old_token.used_at = datetime.now(timezone.utc)

    new_token = generate_verification_token()
    new_hashed_token = hash_verification_token(new_token)

    new_verification_token = EmailVerificationToken(
        user_id=user.id, 
        token_hash =new_hashed_token,
        created_at=datetime.now(timezone.utc),
        expires_at=get_token_expiry(),
        used_at=None
    )

    db.add(new_verification_token)
    
    try:
        db.flush()
        await send_mail(email, new_token)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unable to complete verification email request.")
    
    return {"message": "Verification email sent."}

@router.post("/auth/login",  response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session= Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()

    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized. Incorrect password or email.")
    
    verify_pass = verify_password(form_data.password, user.hashed_password)

    if not verify_pass:
        raise HTTPException(status_code=401, detail="Unauthorized. Incorrect password or email.")
    
    if not user.is_verified:
        raise HTTPException(status_code=400, detail="Verify your email first.")
       

    access_token = create_access_token(user.id)

    return {"access_token": access_token, "token_type": "bearer"}





    