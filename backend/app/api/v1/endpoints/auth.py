from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.auth_service import AuthService
from app.schemas.auth import LoginDTO, Token, UserCreate, UserResponse
from app.schemas.response import ResponseModel
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()

@router.post("/login", response_model=ResponseModel[Token])
async def login(
    login_data: LoginDTO,
    db: AsyncSession = Depends(get_db)
):
    service = AuthService(db)
    token = await service.authenticate(login_data)
    return ResponseModel(data=token)

@router.post("/register", response_model=ResponseModel[UserResponse])
async def register(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    service = AuthService(db)
    user = await service.register(user_in)
    return ResponseModel(data=UserResponse.model_validate(user))

@router.get("/me", response_model=ResponseModel[UserResponse])
async def read_users_me(
    current_user: User = Depends(get_current_user)
):
    return ResponseModel(data=UserResponse.model_validate(current_user))
