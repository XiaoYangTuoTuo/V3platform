"""徽章系统 Schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class BadgeBase(BaseModel):
    """徽章基础 Schema"""
    name: str = Field(..., min_length=1, max_length=100)
    display_name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    icon_url: Optional[str] = None
    requirement: Optional[str] = None
    category: Optional[str] = None


class BadgeCreate(BadgeBase):
    """创建徽章"""
    pass


class BadgeResponse(BadgeBase):
    """徽章响应"""
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserBadgeResponse(BaseModel):
    """用户徽章响应"""
    id: str
    user_id: str
    badge_id: str
    earned_at: datetime
    badge: BadgeResponse
    
    class Config:
        from_attributes = True


class PointsRuleBase(BaseModel):
    """积分规则基础 Schema"""
    action_type: str = Field(..., min_length=1, max_length=100)
    points: int
    daily_limit: int = Field(default=-1, ge=-1)
    description: Optional[str] = None
    is_active: int = Field(default=1, ge=0, le=1)


class PointsRuleCreate(PointsRuleBase):
    """创建积分规则"""
    pass


class PointsRuleUpdate(BaseModel):
    """更新积分规则"""
    points: Optional[int] = None
    daily_limit: Optional[int] = Field(None, ge=-1)
    description: Optional[str] = None
    is_active: Optional[int] = Field(None, ge=0, le=1)


class PointsRuleResponse(PointsRuleBase):
    """积分规则响应"""
    id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PointsShopBase(BaseModel):
    """积分商城基础 Schema"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    points_cost: int = Field(..., ge=1)
    category: Optional[str] = None
    image_url: Optional[str] = None
    stock: int = Field(default=-1, ge=-1)
    is_available: int = Field(default=1, ge=0, le=1)


class PointsShopCreate(PointsShopBase):
    """创建积分商城商品"""
    pass


class PointsShopUpdate(BaseModel):
    """更新积分商城商品"""
    name: Optional[str] = None
    description: Optional[str] = None
    points_cost: Optional[int] = Field(None, ge=1)
    category: Optional[str] = None
    image_url: Optional[str] = None
    stock: Optional[int] = Field(None, ge=-1)
    is_available: Optional[int] = Field(None, ge=0, le=1)


class PointsShopResponse(PointsShopBase):
    """积分商城商品响应"""
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserPointsSummary(BaseModel):
    """用户积分摘要"""
    user_id: str
    username: str
    total_points: int
    available_points: int  # 可用积分（扣除已兑换）
    badges: List[BadgeResponse] = []
    rank: Optional[int] = None

