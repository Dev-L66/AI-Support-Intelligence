from pydantic import BaseModel, EmailStr, Field, ConfigDict
from enum import StrEnum


class RegisterRequest(BaseModel):
    email: EmailStr 
    password: str = Field(min_length=8, max_length=128)

class LoginRequest(BaseModel):
    email: EmailStr 
    password: str = Field(min_length=8, max_length=128)

class UserRole(StrEnum):
    ADMIN = "admin"
    AGENT = "agent"
    CUSTOMER = "customer"

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    role: UserRole
    is_verified: bool = Field(default=False)