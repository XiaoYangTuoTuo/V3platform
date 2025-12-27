from typing import Optional, List
from sqlalchemy import select
from app.db.repository import BaseRepository
from app.models.student import Student

class StudentRepository(BaseRepository[Student]):
    async def get_by_student_id(self, student_id: str) -> Optional[Student]:
        result = await self.session.execute(
            select(Student).where(Student.student_id == student_id)
        )
        return result.scalars().first()
    
    async def search(self, query: str) -> List[Student]:
        # Simple search by name or student_id
        stmt = select(Student).where(
            (Student.name.contains(query)) | 
            (Student.student_id.contains(query))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
