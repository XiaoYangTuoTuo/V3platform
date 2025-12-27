from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CollationRecordBase(BaseModel):
    """校勘记录基础 Schema"""
    text_id: int
    content: str = Field(..., min_length=1)
    type: Optional[str] = "note"
    visibility: Optional[str] = "public"


class CollationRecordCreate(CollationRecordBase):
    """创建校勘记录"""
    pass


class CollationRecordResponse(CollationRecordBase):
    """校勘记录响应"""
    id: str
    user_id: str
    version: Optional[int] = 1
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class UserPointBase(BaseModel):
    """积分基础 Schema"""
    action_type: str
    points: int


class UserPointCreate(UserPointBase):
    """创建积分记录"""
    pass


class UserPointResponse(UserPointBase):
    """积分响应"""
    id: str
    user_id: str
    timestamp: datetime
    
    class Config:
        from_attributes = True
