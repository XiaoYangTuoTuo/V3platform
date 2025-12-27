from typing import Optional
from sqlalchemy import select
from app.db.repository import BaseRepository
from app.models.user import User

class UserRepository(BaseRepository[User]):
    async def get_by_username(self, username: str) -> Optional[User]:
        result = await self.session.execute(
            select(User).where(User.username == username)
        )
        return result.scalars().first()
