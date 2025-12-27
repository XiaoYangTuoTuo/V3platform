from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class StudentBase(BaseModel):
    student_id: str = Field(..., description="学号")
    name: str = Field(..., description="姓名")
    email: Optional[EmailStr] = None
    class_name: Optional[str] = None

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    class_name: Optional[str] = None

class StudentResponse(StudentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
