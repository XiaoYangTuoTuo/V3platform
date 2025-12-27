"""典籍共读 Schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class AnnotationBase(BaseModel):
    """批注基础 Schema"""
    text_id: int
    content: str = Field(..., min_length=1)
    color: str = Field(default="#FFD700")
    is_public: bool = True


class AnnotationCreate(AnnotationBase):
    """创建批注"""
    pass


class AnnotationUpdate(BaseModel):
    """更新批注"""
    content: Optional[str] = None
    color: Optional[str] = None
    is_public: Optional[bool] = None
    quality_score: Optional[int] = Field(None, ge=0, le=100)


class AnnotationResponse(AnnotationBase):
    """批注响应"""
    id: str
    user_id: str
    quality_score: int
    created_at: datetime
    updated_at: datetime
    user_username: Optional[str] = None
    
    class Config:
        from_attributes = True


class NoteBase(BaseModel):
    """笔记基础 Schema"""
    document_id: int
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    tags: Optional[str] = None
    is_public: bool = False


class NoteCreate(NoteBase):
    """创建笔记"""
    pass


class NoteUpdate(BaseModel):
    """更新笔记"""
    title: Optional[str] = None
    content: Optional[str] = None
    tags: Optional[str] = None
    is_public: Optional[bool] = None


class NoteResponse(NoteBase):
    """笔记响应"""
    id: str
    user_id: str
    like_count: int
    created_at: datetime
    updated_at: datetime
    user_username: Optional[str] = None
    
    class Config:
        from_attributes = True


class DiscussionBase(BaseModel):
    """讨论基础 Schema"""
    content: str = Field(..., min_length=1)
    note_id: Optional[str] = None
    text_id: Optional[int] = None
    parent_id: Optional[str] = None


class DiscussionCreate(DiscussionBase):
    """创建讨论"""
    pass


class DiscussionResponse(DiscussionBase):
    """讨论响应"""
    id: str
    user_id: str
    like_count: int
    created_at: datetime
    user_username: Optional[str] = None
    replies: List['DiscussionResponse'] = []
    
    class Config:
        from_attributes = True


DiscussionResponse.model_rebuild()

