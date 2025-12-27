from typing import Optional, List
from sqlalchemy import select
from app.db.repository import BaseRepository
from app.models.assignment import Assignment

class AssignmentRepository(BaseRepository[Assignment]):
    async def get_by_course(self, course_id: int) -> List[Assignment]:
        result = await self.session.execute(
            select(Assignment).where(Assignment.course_id == course_id)
        )
        return result.scalars().all()
    
    async def search(self, query: str) -> List[Assignment]:
        stmt = select(Assignment).where(Assignment.title.contains(query))
        result = await self.session.execute(stmt)
        return result.scalars().all()
