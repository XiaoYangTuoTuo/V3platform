from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime

class AssignmentBase(BaseModel):
    title: str = Field(..., description="作业标题")
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    course_id: int = Field(..., description="所属课程ID")

class AssignmentCreate(AssignmentBase):
    pass

class AssignmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    course_id: Optional[int] = None

class AssignmentResponse(AssignmentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
