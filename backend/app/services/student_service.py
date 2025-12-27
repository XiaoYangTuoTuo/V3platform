from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.student_repository import StudentRepository
from app.schemas.student import StudentCreate, StudentUpdate, StudentResponse
from app.models.student import Student
from app.core.exceptions import AppException

class StudentService:
    def __init__(self, session: AsyncSession):
        self.repository = StudentRepository(Student, session)

    async def get_students(self, skip: int = 0, limit: int = 100, query: Optional[str] = None) -> List[Student]:
        if query:
            return await self.repository.search(query)
        return await self.repository.get_all(skip=skip, limit=limit)

    async def create_student(self, student_in: StudentCreate) -> Student:
        existing = await self.repository.get_by_student_id(student_in.student_id)
        if existing:
            raise AppException(code="STUDENT_EXISTS", message=f"学号 {student_in.student_id} 已存在", status_code=409)
        
        return await self.repository.create(student_in.model_dump())

    async def update_student(self, student_id: int, student_in: StudentUpdate) -> Student:
        student = await self.repository.get(student_id)
        if not student:
            raise AppException(code="STUDENT_NOT_FOUND", message="学生未找到", status_code=404)
        
        update_data = student_in.model_dump(exclude_unset=True)
        return await self.repository.update(student_id, update_data)

    async def delete_student(self, student_id: int) -> bool:
        success = await self.repository.delete(student_id)
        if not success:
            raise AppException(code="STUDENT_NOT_FOUND", message="学生未找到", status_code=404)
        return True
