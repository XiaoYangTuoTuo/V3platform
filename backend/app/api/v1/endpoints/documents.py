from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List, Optional
from app.db.session import get_db
from app.schemas.document import DocumentCreate, DocumentUpdate, DocumentResponse, DocumentDetail
from app.models.document import Document
from app.api.deps import get_current_user, get_current_admin
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def create_document(
    doc_data: DocumentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """创建文献（管理员）"""
    new_doc = Document(**doc_data.model_dump())
    db.add(new_doc)
    await db.commit()
    await db.refresh(new_doc)
    
    return DocumentResponse.model_validate(new_doc)


@router.get("/", response_model=List[DocumentResponse])
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    search: Optional[str] = None,
    dynasty: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取文献列表"""
    query = select(Document)
    
    # 搜索过滤
    if search:
        query = query.where(
            or_(
                Document.title.contains(search),
                Document.author.contains(search)
            )
        )
    
    # 朝代过滤
    if dynasty:
        query = query.where(Document.dynasty == dynasty)
    
    query = query.offset(skip).limit(limit).order_by(Document.created_at.desc())
    
    result = await db.execute(query)
    documents = result.scalars().all()
    
    return [DocumentResponse.model_validate(doc) for doc in documents]


@router.get("/{document_id}", response_model=DocumentDetail)
async def get_document(
    document_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取文献详情（含文本）"""
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文献不存在"
        )
    
    return DocumentDetail.model_validate(document)


@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: int,
    doc_data: DocumentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """更新文献（管理员）"""
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文献不存在"
        )
    
    # 更新字段
    for key, value in doc_data.model_dump(exclude_unset=True).items():
        setattr(document, key, value)
    
    await db.commit()
    await db.refresh(document)
    
    return DocumentResponse.model_validate(document)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """删除文献（管理员）"""
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文献不存在"
        )
    
    await db.delete(document)
    await db.commit()


@router.get("/{document_id}/versions", response_model=List[DocumentResponse])
async def get_document_versions(
    document_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取文献的所有版本"""
    # 查找以该文献为父文献的所有版本
    result = await db.execute(
        select(Document).where(Document.parent_id == document_id)
    )
    versions = result.scalars().all()
    
    return [DocumentResponse.model_validate(doc) for doc in versions]
