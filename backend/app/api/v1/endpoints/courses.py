from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.course_service import CourseService
from app.schemas.course import CourseCreate, CourseUpdate, CourseResponse
from app.schemas.response import ResponseModel
from app.api.deps import get_current_user

router = APIRouter()

@router.get("/", response_model=ResponseModel[List[CourseResponse]])
async def list_courses(
    skip: int = 0,
    limit: int = 100,
    q: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = CourseService(db)
    courses = await service.get_courses(skip, limit, q)
    return ResponseModel(data=courses, meta={"page": skip // limit + 1, "per_page": limit, "total": len(courses)}) 

@router.post("/", response_model=ResponseModel[CourseResponse])
async def create_course(
    course: CourseCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = CourseService(db)
    new_course = await service.create_course(course)
    return ResponseModel(data=new_course)

@router.put("/{course_id}", response_model=ResponseModel[CourseResponse])
async def update_course(
    course_id: int,
    course: CourseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = CourseService(db)
    updated_course = await service.update_course(course_id, course)
    return ResponseModel(data=updated_course)

@router.delete("/{course_id}", response_model=ResponseModel[bool])
async def delete_course(
    course_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = CourseService(db)
    await service.delete_course(course_id)
    return ResponseModel(data=True, message="Course deleted successfully")
