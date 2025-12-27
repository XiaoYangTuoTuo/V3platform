from typing import Optional
from pydantic import BaseModel

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

class LoginDTO(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "student"
    avatar: Optional[str] = None

class UserUpdate(BaseModel):
    password: Optional[str] = None
    role: Optional[str] = None
    avatar: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    username: str
    role: str
    avatar: Optional[str] = None
    created_at: Optional[str] = None
    
    class Config:
        from_attributes = True
