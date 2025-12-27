from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.assignment_repository import AssignmentRepository
from app.schemas.assignment import AssignmentCreate, AssignmentUpdate
from app.models.assignment import Assignment
from app.core.exceptions import AppException

class AssignmentService:
    def __init__(self, session: AsyncSession):
        self.repository = AssignmentRepository(Assignment, session)

    async def get_assignments(self, skip: int = 0, limit: int = 100, query: Optional[str] = None) -> List[Assignment]:
        if query:
            return await self.repository.search(query)
        return await self.repository.get_all(skip=skip, limit=limit)
    
    async def get_assignments_by_course(self, course_id: int) -> List[Assignment]:
        return await self.repository.get_by_course(course_id)

    async def create_assignment(self, assignment_in: AssignmentCreate) -> Assignment:
        return await self.repository.create(assignment_in.model_dump())

    async def update_assignment(self, assignment_id: int, assignment_in: AssignmentUpdate) -> Assignment:
        assignment = await self.repository.get(assignment_id)
        if not assignment:
            raise AppException(code="ASSIGNMENT_NOT_FOUND", message="作业未找到", status_code=404)
        
        update_data = assignment_in.model_dump(exclude_unset=True)
        return await self.repository.update(assignment_id, update_data)

    async def delete_assignment(self, assignment_id: int) -> bool:
        success = await self.repository.delete(assignment_id)
        if not success:
            raise AppException(code="ASSIGNMENT_NOT_FOUND", message="作业未找到", status_code=404)
        return True
