from typing import Optional, List
from sqlalchemy import select
from app.db.repository import BaseRepository
from app.models.course import Course

class CourseRepository(BaseRepository[Course]):
    async def get_by_code(self, course_code: str) -> Optional[Course]:
        result = await self.session.execute(
            select(Course).where(Course.course_code == course_code)
        )
        return result.scalars().first()
    
    async def search(self, query: str) -> List[Course]:
        stmt = select(Course).where(
            (Course.name.contains(query)) | 
            (Course.course_code.contains(query))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
