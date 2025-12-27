from datetime import timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import verify_password, create_access_token, get_password_hash
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginDTO, Token, UserCreate
from app.core.exceptions import AppException
from app.core.config import settings

class AuthService:
    def __init__(self, session: AsyncSession):
        self.repository = UserRepository(User, session)

    async def authenticate(self, login_data: LoginDTO) -> Token:
        user = await self.repository.get_by_username(login_data.username)
        if not user or not verify_password(login_data.password, user.password):
            raise AppException(
                code="AUTH_FAILED",
                message="用户名或密码错误",
                status_code=401
            )
        
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": str(user.id), "role": user.role},
            expires_delta=access_token_expires
        )
        
        return Token(access_token=access_token, token_type="bearer")

    async def register(self, user_in: UserCreate) -> User:
        existing = await self.repository.get_by_username(user_in.username)
        if existing:
            raise AppException(
                code="USER_EXISTS",
                message="用户已存在",
                status_code=409
            )
        
        hashed_pw = get_password_hash(user_in.password)
        user_data = user_in.model_dump()
        user_data["password"] = hashed_pw
        
        # User ID generation should be handled by DB or app. 
        # Assuming model has default uuid or we generate it here?
        # Model definition usually handles it, or auto-increment. 
        # User model (Step 136) has id = Column(String(36)). No default!
        # I MUST generate UUID here.
        import uuid
        user_data["id"] = str(uuid.uuid4())
        
        return await self.repository.create(user_data)
