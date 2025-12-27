from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime

class CourseBase(BaseModel):
    course_code: str = Field(..., description="课程代码")
    name: str = Field(..., description="课程名称")
    description: Optional[str] = None
    term: Optional[str] = None
    teacher_id: Optional[int] = None

class CourseCreate(CourseBase):
    pass

class CourseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    term: Optional[str] = None
    teacher_id: Optional[int] = None

class CourseResponse(CourseBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
