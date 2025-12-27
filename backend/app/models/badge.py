"""徽章系统模型"""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Badge(Base):
    """徽章定义模型"""
    __tablename__ = "badges"
    
    id = Column(String(36), primary_key=True)
    name = Column(String(100), nullable=False, unique=True)  # 徽章名称
    display_name = Column(String(100), nullable=False)  # 显示名称
    description = Column(Text)  # 徽章描述
    icon_url = Column(String(500))  # 图标URL
    requirement = Column(Text)  # 获取条件描述
    category = Column(String(50))  # 分类：校勘、版本、共读等
    created_at = Column(DateTime, default=datetime.utcnow)


class UserBadge(Base):
    """用户徽章关联模型"""
    __tablename__ = "user_badges"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    badge_id = Column(String(36), ForeignKey("badges.id"), nullable=False, index=True)
    earned_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="badges_earned")
    badge = relationship("Badge")


class PointsRule(Base):
    """积分规则模型"""
    __tablename__ = "points_rules"
    
    id = Column(String(36), primary_key=True)
    action_type = Column(String(100), nullable=False, unique=True)  # 行为类型
    points = Column(Integer, nullable=False)  # 积分值
    daily_limit = Column(Integer, default=-1)  # 每日上限，-1表示无上限
    description = Column(Text)  # 规则描述
    is_active = Column(Integer, default=1)  # 是否启用：1启用，0禁用
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PointsShop(Base):
    """积分商城模型"""
    __tablename__ = "points_shop"
    
    id = Column(String(36), primary_key=True)
    name = Column(String(200), nullable=False)  # 商品名称
    description = Column(Text)  # 商品描述
    points_cost = Column(Integer, nullable=False)  # 所需积分
    category = Column(String(50))  # 分类：资料、功能、实物等
    image_url = Column(String(500))  # 商品图片
    stock = Column(Integer, default=-1)  # 库存，-1表示无限
    is_available = Column(Integer, default=1)  # 是否可用
    created_at = Column(DateTime, default=datetime.utcnow)

