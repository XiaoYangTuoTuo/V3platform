from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.student_service import StudentService
from app.schemas.student import StudentCreate, StudentUpdate, StudentResponse
from app.schemas.response import ResponseModel
from app.api.deps import get_current_user

router = APIRouter()

@router.get("/", response_model=ResponseModel[List[StudentResponse]])
async def list_students(
    skip: int = 0,
    limit: int = 100,
    q: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = StudentService(db)
    students = await service.get_students(skip, limit, q)
    return ResponseModel(data=students, meta={"page": skip // limit + 1, "per_page": limit, "total": len(students)}) # Simplified meta

@router.post("/", response_model=ResponseModel[StudentResponse])
async def create_student(
    student: StudentCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = StudentService(db)
    new_student = await service.create_student(student)
    return ResponseModel(data=new_student)

@router.put("/{student_id}", response_model=ResponseModel[StudentResponse])
async def update_student(
    student_id: int,
    student: StudentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = StudentService(db)
    updated_student = await service.update_student(student_id, student)
    return ResponseModel(data=updated_student)

@router.delete("/{student_id}", response_model=ResponseModel[bool])
async def delete_student(
    student_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    service = StudentService(db)
    await service.delete_student(student_id)
    return ResponseModel(data=True, message="Student deleted successfully")
