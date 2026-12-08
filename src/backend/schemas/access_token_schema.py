from pydantic import BaseModel, EmailStr, Field, ConfigDict



class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"