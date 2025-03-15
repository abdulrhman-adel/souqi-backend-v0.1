from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from uuid import UUID
from datetime import datetime

from app.auth.config import auth_config


class UserBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email:  EmailStr
    password: str
    remember: Optional[bool] = False

class Token(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = auth_config.ACCESS_TOKEN_HEADERS

class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[datetime] = None
    type: Optional[str] = None

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class TokenWithUserData(Token):
    id: UUID
    first_name: str
    last_name: str
    email: EmailStr
    is_active: bool
    is_verified: bool
    
class VerificationTokenRequest(BaseModel):
    email:  EmailStr
    verification_token: str

class ResendVerificationTokenRequest(BaseModel):
    email:  EmailStr

class UserResponse(UserBase):
    id: UUID
    is_active: bool
    is_verified: bool
    role: str
    created_at: datetime
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True

class UserStatus(BaseModel):
    access_token: str