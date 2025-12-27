from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List
from uuid import uuid4
from app.db.session import get_db
from app.schemas.response import ResponseModel
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.schemas.collation import UserPointResponse
from app.models.user import User
from app.models.points import UserPoint
from app.core.security import get_password_hash
from app.api.deps import get_current_user, get_current_admin

router = APIRouter()


@router.post("/", response_model=ResponseModel[UserResponse], status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """创建用户（管理员）"""
    # 检查用户名是否已存在
    result = await db.execute(
        select(User).where(User.username == user_data.username)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 创建用户
    new_user = User(
        id=str(uuid4()),
        username=user_data.username,
        password=get_password_hash(user_data.password),
        role=user_data.role,
        avatar=user_data.avatar
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    return ResponseModel(data=UserResponse.model_validate(new_user))


@router.get("/", response_model=ResponseModel[List[UserResponse]])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户列表"""
    result = await db.execute(
        select(User).offset(skip).limit(limit)
    )
    users = result.scalars().all()
    return ResponseModel(data=[UserResponse.model_validate(user) for user in users])


@router.get("/me", response_model=ResponseModel[UserResponse])
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """获取当前用户信息"""
    return ResponseModel(data=UserResponse.model_validate(current_user))


@router.get("/{user_id}", response_model=ResponseModel[UserResponse])
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取指定用户信息"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return ResponseModel(data=UserResponse.model_validate(user))


@router.put("/{user_id}", response_model=ResponseModel[UserResponse])
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新用户信息"""
    # 只能更新自己的信息，或管理员可更新所有
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限修改其他用户信息"
        )
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 更新字段
    if user_data.username:
        user.username = user_data.username
    if user_data.password:
        user.password = get_password_hash(user_data.password)
    if user_data.role and current_user.role == "admin":
        user.role = user_data.role
    if user_data.avatar:
        user.avatar = user_data.avatar
    
    await db.commit()
    await db.refresh(user)
    
    return ResponseModel(data=UserResponse.model_validate(user))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """删除用户（管理员）"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    await db.delete(user)
    await db.commit()
    # 204 No Content returns no body, so no ResponseModel needed here.


@router.get("/{user_id}/points", response_model=dict)
async def get_user_points(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户积分统计"""
    # 只能查看自己的积分，或管理员可查看所有
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限查看其他用户积分"
        )
    
    # 计算总积分
    result = await db.execute(
        select(func.sum(UserPoint.points)).where(UserPoint.user_id == user_id)
    )
    total_points = result.scalar() or 0
    
    # 获取积分记录
    result = await db.execute(
        select(UserPoint)
        .where(UserPoint.user_id == user_id)
        .order_by(UserPoint.timestamp.desc())
        .limit(20)
    )
    records = result.scalars().all()
    
    return {
        "user_id": user_id,
        "total_points": total_points,
        "recent_records": [UserPointResponse.model_validate(r) for r in records]
    }
