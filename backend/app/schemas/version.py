"""版本管理 Schemas"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class VersionBase(BaseModel):
    """版本基础 Schema"""
    document_id: int
    version_name: str = Field(..., min_length=1, max_length=200)
    version_type: Optional[str] = None
    era: Optional[str] = None
    region: Optional[str] = None
    publisher: Optional[str] = None
    publish_date: Optional[str] = None
    image_url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    influence_score: int = Field(default=0, ge=0, le=100)


class VersionCreate(VersionBase):
    """创建版本"""
    pass


class VersionUpdate(BaseModel):
    """更新版本"""
    version_name: Optional[str] = None
    version_type: Optional[str] = None
    era: Optional[str] = None
    region: Optional[str] = None
    publisher: Optional[str] = None
    publish_date: Optional[str] = None
    image_url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    influence_score: Optional[int] = Field(None, ge=0, le=100)


class VersionResponse(VersionBase):
    """版本响应"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class VersionRelationBase(BaseModel):
    """版本关系基础 Schema"""
    source_version_id: int
    target_version_id: int
    relation_type: Optional[str] = None
    strength: int = Field(default=1, ge=1, le=10)
    description: Optional[str] = None


class VersionRelationCreate(VersionRelationBase):
    """创建版本关系"""
    pass


class VersionRelationResponse(VersionRelationBase):
    """版本关系响应"""
    id: int
    created_at: datetime
    source_version: Optional[VersionResponse] = None
    target_version: Optional[VersionResponse] = None
    
    class Config:
        from_attributes = True


class VersionGraphNode(BaseModel):
    """知识图谱节点"""
    id: int
    label: str
    title: str
    size: int  # 节点大小（基于影响力）
    color: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class VersionGraphEdge(BaseModel):
    """知识图谱边"""
    from_id: int
    to_id: int
    label: Optional[str] = None
    width: int  # 边线粗细（基于关系强度）
    color: Optional[str] = None


class VersionGraphResponse(BaseModel):
    """知识图谱响应"""
    nodes: List[VersionGraphNode]
    edges: List[VersionGraphEdge]

