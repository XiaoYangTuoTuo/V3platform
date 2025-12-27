from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class TextBase(BaseModel):
    """文本基础 Schema"""
    document_id: int
    chapter: Optional[str] = None
    sentence_index: Optional[int] = None
    content: str
    collation_notes: Optional[str] = None


class TextCreate(TextBase):
    """创建文本"""
    pass


class TextResponse(TextBase):
    """文本响应"""
    id: int
    
    class Config:
        from_attributes = True


class DocumentBase(BaseModel):
    """文献基础 Schema"""
    title: str = Field(..., min_length=1, max_length=500)
    author: Optional[str] = None
    dynasty: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    cover_image: Optional[str] = None
    parent_id: Optional[int] = None


class DocumentCreate(DocumentBase):
    """创建文献"""
    pass


class DocumentUpdate(BaseModel):
    """更新文献"""
    title: Optional[str] = None
    author: Optional[str] = None
    dynasty: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    cover_image: Optional[str] = None


class DocumentResponse(DocumentBase):
    """文献响应"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class DocumentDetail(DocumentResponse):
    """文献详情（包含文本）"""
    texts: List[TextResponse] = []
