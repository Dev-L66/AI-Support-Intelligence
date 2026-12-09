import secrets
import hashlib
from datetime import datetime, timedelta, timezone


def generate_verification_token() -> str:
    token  = secrets.token_urlsafe(32)
    return token



def hash_verification_token(token:str) -> str:
    hashed_token = hashlib.sha256(token.encode()).hexdigest()
    return hashed_token

def get_token_expiry() -> datetime:
    expiry_time = datetime.now(timezone.utc) + timedelta(minutes=30)
    return expiry_time
