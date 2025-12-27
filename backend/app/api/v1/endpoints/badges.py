"""徽章系统 API"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from sqlalchemy.orm import joinedload, selectinload
from typing import List, Optional
from uuid import uuid4
from app.db.session import get_db
from app.schemas.badge import (
    BadgeCreate, BadgeResponse,
    UserBadgeResponse,
    PointsRuleCreate, PointsRuleUpdate, PointsRuleResponse,
    PointsShopCreate, PointsShopUpdate, PointsShopResponse,
    UserPointsSummary
)
from app.models.badge import Badge, UserBadge, PointsRule, PointsShop
from app.models.user import User
from app.models.points import UserPoint
from app.api.deps import get_current_user, get_current_admin

router = APIRouter()


@router.post("/badges", response_model=BadgeResponse, status_code=status.HTTP_201_CREATED)
async def create_badge(
    badge_data: BadgeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """创建徽章（管理员）"""
    new_badge = Badge(
        id=str(uuid4()),
        **badge_data.model_dump()
    )
    db.add(new_badge)
    await db.commit()
    await db.refresh(new_badge)
    
    return BadgeResponse.model_validate(new_badge)


@router.get("/badges", response_model=List[BadgeResponse])
async def list_badges(
    category: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取徽章列表"""
    query = select(Badge)
    
    if category:
        query = query.where(Badge.category == category)
    
    query = query.order_by(Badge.created_at)
    
    result = await db.execute(query)
    badges = result.scalars().all()
    
    return [BadgeResponse.model_validate(b) for b in badges]


@router.get("/badges/my", response_model=List[UserBadgeResponse])
async def get_my_badges(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的徽章 - 优化N+1查询"""
    # 使用joinedload预加载badge关联
    result = await db.execute(
        select(UserBadge)
        .options(joinedload(UserBadge.badge))
        .where(UserBadge.user_id == current_user.id)
        .order_by(desc(UserBadge.earned_at))
    )
    user_badges = result.unique().scalars().all()
    
    response_list = []
    for ub in user_badges:
        if ub.badge:
            response = UserBadgeResponse.model_validate(ub)
            response.badge = BadgeResponse.model_validate(ub.badge)
            response_list.append(response)
    
    return response_list


@router.post("/badges/{badge_id}/earn", response_model=UserBadgeResponse)
async def earn_badge(
    badge_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取徽章（自动或手动）"""
    # 检查徽章是否存在
    badge_result = await db.execute(select(Badge).where(Badge.id == badge_id))
    badge = badge_result.scalar_one_or_none()
    
    if not badge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="徽章不存在"
        )
    
    # 检查是否已获得
    existing_result = await db.execute(
        select(UserBadge).where(
            UserBadge.user_id == current_user.id,
            UserBadge.badge_id == badge_id
        )
    )
    if existing_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您已拥有此徽章"
        )
    
    # 创建用户徽章记录
    user_badge = UserBadge(
        id=str(uuid4()),
        user_id=current_user.id,
        badge_id=badge_id
    )
    db.add(user_badge)
    await db.commit()
    await db.refresh(user_badge)
    
    response = UserBadgeResponse.model_validate(user_badge)
    response.badge = BadgeResponse.model_validate(badge)
    return response


@router.post("/points-rules", response_model=PointsRuleResponse, status_code=status.HTTP_201_CREATED)
async def create_points_rule(
    rule_data: PointsRuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """创建积分规则（管理员）"""
    new_rule = PointsRule(
        id=str(uuid4()),
        **rule_data.model_dump()
    )
    db.add(new_rule)
    await db.commit()
    await db.refresh(new_rule)
    
    return PointsRuleResponse.model_validate(new_rule)


@router.get("/points-rules", response_model=List[PointsRuleResponse])
async def list_points_rules(
    is_active: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取积分规则列表"""
    query = select(PointsRule)
    
    if is_active is not None:
        query = query.where(PointsRule.is_active == is_active)
    
    query = query.order_by(PointsRule.created_at)
    
    result = await db.execute(query)
    rules = result.scalars().all()
    
    return [PointsRuleResponse.model_validate(r) for r in rules]


@router.get("/points/summary", response_model=UserPointsSummary)
async def get_points_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户积分摘要"""
    # 计算总积分
    total_result = await db.execute(
        select(func.coalesce(func.sum(UserPoint.points), 0))
        .where(UserPoint.user_id == current_user.id)
    )
    total_points = total_result.scalar() or 0
    
    # 可用积分（简化处理，实际应该扣除已兑换的）
    available_points = total_points
    
    # 获取徽章
    badges_result = await db.execute(
        select(Badge).join(UserBadge).where(UserBadge.user_id == current_user.id)
    )
    badges = badges_result.scalars().all()
    
    # 计算排名
    rank_result = await db.execute(
        select(
            UserPoint.user_id,
            func.sum(UserPoint.points).label("total")
        )
        .group_by(UserPoint.user_id)
        .order_by(desc("total"))
    )
    rankings = rank_result.all()
    rank = None
    for idx, (user_id, _) in enumerate(rankings, start=1):
        if user_id == current_user.id:
            rank = idx
            break
    
    return UserPointsSummary(
        user_id=current_user.id,
        username=current_user.username,
        total_points=total_points,
        available_points=available_points,
        badges=[BadgeResponse.model_validate(b) for b in badges],
        rank=rank
    )


@router.post("/shop", response_model=PointsShopResponse, status_code=status.HTTP_201_CREATED)
async def create_shop_item(
    item_data: PointsShopCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """创建积分商城商品（管理员）"""
    new_item = PointsShop(
        id=str(uuid4()),
        **item_data.model_dump()
    )
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)
    
    return PointsShopResponse.model_validate(new_item)


@router.get("/shop", response_model=List[PointsShopResponse])
async def list_shop_items(
    category: Optional[str] = None,
    is_available: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取积分商城商品列表"""
    query = select(PointsShop)
    
    if category:
        query = query.where(PointsShop.category == category)
    if is_available is not None:
        query = query.where(PointsShop.is_available == is_available)
    
    query = query.order_by(PointsShop.points_cost)
    
    result = await db.execute(query)
    items = result.scalars().all()
    
    return [PointsShopResponse.model_validate(i) for i in items]


@router.post("/shop/{item_id}/exchange")
async def exchange_item(
    item_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """兑换商品"""
    # 获取商品
    item_result = await db.execute(select(PointsShop).where(PointsShop.id == item_id))
    item = item_result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    if item.is_available == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="商品已下架"
        )
    
    # 检查积分
    points_result = await db.execute(
        select(func.coalesce(func.sum(UserPoint.points), 0))
        .where(UserPoint.user_id == current_user.id)
    )
    available_points = points_result.scalar() or 0
    
    if available_points < item.points_cost:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="积分不足"
        )
    
    # 扣除积分
    deduction = UserPoint(
        id=str(uuid4()),
        user_id=current_user.id,
        action_type="exchange_shop",
        points=-item.points_cost
    )
    db.add(deduction)
    
    # 更新库存
    if item.stock > 0:
        item.stock -= 1
        if item.stock == 0:
            item.is_available = 0
    
    await db.commit()
    
    return {"message": "兑换成功", "remaining_points": available_points - item.points_cost}


