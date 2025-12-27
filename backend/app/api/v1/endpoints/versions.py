"""版本管理 API - 知识图谱工坊"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from typing import List, Optional
from uuid import uuid4
from app.db.session import get_db
from app.schemas.version import (
    VersionCreate, VersionUpdate, VersionResponse,
    VersionRelationCreate, VersionRelationResponse,
    VersionGraphResponse, VersionGraphNode, VersionGraphEdge
)
from app.models.version import Version, VersionRelation
from app.models.document import Document
from app.api.deps import get_current_user, get_current_admin
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=VersionResponse, status_code=status.HTTP_201_CREATED)
async def create_version(
    version_data: VersionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """创建版本（管理员）"""
    # 验证文献是否存在
    result = await db.execute(
        select(Document).where(Document.id == version_data.document_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文献不存在"
        )
    
    new_version = Version(**version_data.model_dump())
    db.add(new_version)
    await db.commit()
    await db.refresh(new_version)
    
    return VersionResponse.model_validate(new_version)


@router.get("/", response_model=List[VersionResponse])
async def list_versions(
    document_id: Optional[int] = None,
    era: Optional[str] = None,
    region: Optional[str] = None,
    version_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取版本列表，支持多维筛选"""
    query = select(Version)
    
    conditions = []
    if document_id:
        conditions.append(Version.document_id == document_id)
    if era:
        conditions.append(Version.era == era)
    if region:
        conditions.append(Version.region == region)
    if version_type:
        conditions.append(Version.version_type == version_type)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.order_by(Version.influence_score.desc())
    
    result = await db.execute(query)
    versions = result.scalars().all()
    
    return [VersionResponse.model_validate(v) for v in versions]


@router.get("/{version_id}", response_model=VersionResponse)
async def get_version(
    version_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取版本详情"""
    result = await db.execute(select(Version).where(Version.id == version_id))
    version = result.scalar_one_or_none()
    
    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="版本不存在"
        )
    
    return VersionResponse.model_validate(version)


@router.post("/relations", response_model=VersionRelationResponse, status_code=status.HTTP_201_CREATED)
async def create_version_relation(
    relation_data: VersionRelationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """创建版本关系（管理员）"""
    # 验证版本是否存在
    result1 = await db.execute(select(Version).where(Version.id == relation_data.source_version_id))
    result2 = await db.execute(select(Version).where(Version.id == relation_data.target_version_id))
    
    if not result1.scalar_one_or_none() or not result2.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="版本不存在"
        )
    
    new_relation = VersionRelation(**relation_data.model_dump())
    db.add(new_relation)
    await db.commit()
    await db.refresh(new_relation)
    
    return VersionRelationResponse.model_validate(new_relation)


@router.get("/graph/{document_id}", response_model=VersionGraphResponse)
async def get_version_graph(
    document_id: int,
    era: Optional[str] = None,
    region: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """生成版本谱系图数据"""
    # 获取符合条件的版本
    query = select(Version).where(Version.document_id == document_id)
    
    conditions = []
    if era:
        conditions.append(Version.era == era)
    if region:
        conditions.append(Version.region == region)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    result = await db.execute(query)
    versions = result.scalars().all()
    
    if not versions:
        return VersionGraphResponse(nodes=[], edges=[])
    
    version_ids = [v.id for v in versions]
    
    # 获取版本关系
    result = await db.execute(
        select(VersionRelation).where(
            and_(
                VersionRelation.source_version_id.in_(version_ids),
                VersionRelation.target_version_id.in_(version_ids)
            )
        )
    )
    relations = result.scalars().all()
    
    # 构建节点
    nodes = []
    for v in versions:
        nodes.append(VersionGraphNode(
            id=v.id,
            label=v.version_name,
            title=f"{v.version_name} ({v.era or ''})",
            size=max(20, v.influence_score),  # 节点大小基于影响力
            metadata={
                "type": v.version_type,
                "era": v.era,
                "region": v.region,
                "image_url": v.image_url
            }
        ))
    
    # 构建边
    edges = []
    for r in relations:
        edges.append(VersionGraphEdge(
            from_id=r.source_version_id,
            to_id=r.target_version_id,
            label=r.relation_type,
            width=r.strength,  # 边线粗细基于关系强度
            color="#4CAF50" if r.strength >= 5 else "#757575"
        ))
    
    return VersionGraphResponse(nodes=nodes, edges=edges)

