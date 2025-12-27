from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.course_repository import CourseRepository
from app.schemas.course import CourseCreate, CourseUpdate
from app.models.course import Course
from app.core.exceptions import AppException

class CourseService:
    def __init__(self, session: AsyncSession):
        self.repository = CourseRepository(Course, session)

    async def get_courses(self, skip: int = 0, limit: int = 100, query: Optional[str] = None) -> List[Course]:
        if query:
            return await self.repository.search(query)
        return await self.repository.get_all(skip=skip, limit=limit)

    async def create_course(self, course_in: CourseCreate) -> Course:
        existing = await self.repository.get_by_code(course_in.course_code)
        if existing:
            raise AppException(
                code="COURSE_EXISTS", 
                message=f"课程代码 {course_in.course_code} 已存在", 
                status_code=409
            )
        
        return await self.repository.create(course_in.model_dump())

    async def update_course(self, course_id: int, course_in: CourseUpdate) -> Course:
        course = await self.repository.get(course_id)
        if not course:
            raise AppException(code="COURSE_NOT_FOUND", message="课程未找到", status_code=404)
        
        update_data = course_in.model_dump(exclude_unset=True)
        return await self.repository.update(course_id, update_data)

    async def delete_course(self, course_id: int) -> bool:
        success = await self.repository.delete(course_id)
        if not success:
            raise AppException(code="COURSE_NOT_FOUND", message="课程未找到", status_code=404)
        return True
