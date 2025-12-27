from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.db.session import get_db
from app.schemas.document import TextCreate, TextResponse
from app.models.document import Text, Document
from app.api.deps import get_current_user, get_current_admin
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=TextResponse, status_code=status.HTTP_201_CREATED)
async def create_text(
    text_data: TextCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """创建文本（管理员）"""
    # 验证文献是否存在
    result = await db.execute(
        select(Document).where(Document.id == text_data.document_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文献不存在"
        )
    
    new_text = Text(**text_data.model_dump())
    db.add(new_text)
    await db.commit()
    await db.refresh(new_text)
    
    return TextResponse.model_validate(new_text)


@router.get("/", response_model=List[TextResponse])
async def list_texts(
    document_id: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db)
):
    """获取文本列表"""
    query = select(Text)
    
    if document_id:
        query = query.where(Text.document_id == document_id)
    
    query = query.offset(skip).limit(limit).order_by(Text.sentence_index)
    
    result = await db.execute(query)
    texts = result.scalars().all()
    
    return [TextResponse.model_validate(text) for text in texts]


@router.get("/{text_id}", response_model=TextResponse)
async def get_text(
    text_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取指定文本"""
    result = await db.execute(select(Text).where(Text.id == text_id))
    text = result.scalar_one_or_none()
    
    if not text:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文本不存在"
        )
    
    return TextResponse.model_validate(text)


@router.get("/search/", response_model=List[TextResponse])
async def search_texts(
    keyword: str = Query(..., min_length=1),
    document_id: Optional[int] = None,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db)
):
    """全文搜索"""
    query = select(Text).where(Text.content.contains(keyword))
    
    if document_id:
        query = query.where(Text.document_id == document_id)
    
    query = query.limit(limit)
    
    result = await db.execute(query)
    texts = result.scalars().all()
    
    return [TextResponse.model_validate(text) for text in texts]


@router.delete("/{text_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_text(
    text_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """删除文本（管理员）"""
    result = await db.execute(select(Text).where(Text.id == text_id))
    text = result.scalar_one_or_none()
    
    if not text:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文本不存在"
        )
    
    await db.delete(text)
    await db.commit()
