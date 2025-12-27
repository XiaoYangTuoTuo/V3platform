"""典籍共读空间 API"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc
from sqlalchemy.orm import selectinload, joinedload
from typing import List, Optional
from uuid import uuid4
from app.db.session import get_db
from app.schemas.co_reading import (
    AnnotationCreate, AnnotationUpdate, AnnotationResponse,
    NoteCreate, NoteUpdate, NoteResponse,
    DiscussionCreate, DiscussionResponse
)
from app.models.co_reading import Annotation, Note, Discussion
from app.models.document import Text, Document
from app.api.deps import get_current_user, require_teacher
from app.models.user import User

router = APIRouter()


@router.post("/annotations", response_model=AnnotationResponse, status_code=status.HTTP_201_CREATED)
async def create_annotation(
    annotation_data: AnnotationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建批注"""
    # 验证文本是否存在
    result = await db.execute(select(Text).where(Text.id == annotation_data.text_id))
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文本不存在"
        )
    
    new_annotation = Annotation(
        id=str(uuid4()),
        user_id=current_user.id,
        **annotation_data.model_dump()
    )
    db.add(new_annotation)
    await db.commit()
    await db.refresh(new_annotation)
    
    # 加载用户信息
    response = AnnotationResponse.model_validate(new_annotation)
    response.user_username = current_user.username
    
    return response


@router.get("/annotations", response_model=List[AnnotationResponse])
async def list_annotations(
    text_id: Optional[int] = None,
    is_public: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取批注列表 - 优化N+1查询"""
    query = select(Annotation).options(joinedload(Annotation.user))
    
    if text_id:
        query = query.where(Annotation.text_id == text_id)
    if is_public is not None:
        query = query.where(Annotation.is_public == is_public)
    
    query = query.order_by(desc(Annotation.created_at))
    
    result = await db.execute(query)
    annotations = result.unique().scalars().all()
    
    # 构建响应
    response_list = []
    for ann in annotations:
        response = AnnotationResponse.model_validate(ann)
        response.user_username = ann.user.username if ann.user else None
        response_list.append(response)
    
    return response_list


@router.patch("/annotations/{annotation_id}/quality", response_model=AnnotationResponse)
async def update_annotation_quality(
    annotation_id: str,
    quality_score: int = Query(..., ge=0, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher)
):
    """更新批注质量评分（教师）"""
    result = await db.execute(select(Annotation).where(Annotation.id == annotation_id))
    annotation = result.scalar_one_or_none()
    
    if not annotation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="批注不存在"
        )
    
    annotation.quality_score = quality_score
    await db.commit()
    await db.refresh(annotation)
    
    user_result = await db.execute(select(User).where(User.id == annotation.user_id))
    user = user_result.scalar_one_or_none()
    response = AnnotationResponse.model_validate(annotation)
    response.user_username = user.username if user else None
    
    return response


@router.post("/notes", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    note_data: NoteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建笔记"""
    # 验证文献是否存在
    result = await db.execute(select(Document).where(Document.id == note_data.document_id))
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文献不存在"
        )
    
    new_note = Note(
        id=str(uuid4()),
        user_id=current_user.id,
        **note_data.model_dump()
    )
    db.add(new_note)
    await db.commit()
    await db.refresh(new_note)
    
    response = NoteResponse.model_validate(new_note)
    response.user_username = current_user.username
    return response


@router.get("/notes", response_model=List[NoteResponse])
async def list_notes(
    document_id: Optional[int] = None,
    is_public: Optional[bool] = None,
    tag: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db)
):
    """获取笔记列表 - 优化N+1查询"""
    query = select(Note).options(joinedload(Note.user))
    
    if document_id:
        query = query.where(Note.document_id == document_id)
    if is_public is not None:
        query = query.where(Note.is_public == is_public)
    if tag:
        query = query.where(Note.tags.contains(tag))
    
    query = query.order_by(desc(Note.like_count), desc(Note.created_at)).limit(limit)
    
    result = await db.execute(query)
    notes = result.unique().scalars().all()
    
    # 构建响应
    response_list = []
    for note in notes:
        response = NoteResponse.model_validate(note)
        response.user_username = note.user.username if note.user else None
        response_list.append(response)
    
    return response_list


@router.post("/notes/{note_id}/like")
async def like_note(
    note_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """点赞笔记"""
    result = await db.execute(select(Note).where(Note.id == note_id))
    note = result.scalar_one_or_none()
    
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="笔记不存在"
        )
    
    note.like_count += 1
    await db.commit()
    
    return {"message": "点赞成功", "like_count": note.like_count}


@router.post("/discussions", response_model=DiscussionResponse, status_code=status.HTTP_201_CREATED)
async def create_discussion(
    discussion_data: DiscussionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建讨论"""
    # 验证关联资源存在
    if discussion_data.note_id:
        result = await db.execute(select(Note).where(Note.id == discussion_data.note_id))
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="笔记不存在"
            )
    elif discussion_data.text_id:
        result = await db.execute(select(Text).where(Text.id == discussion_data.text_id))
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="文本不存在"
            )
    
    new_discussion = Discussion(
        id=str(uuid4()),
        user_id=current_user.id,
        **discussion_data.model_dump()
    )
    db.add(new_discussion)
    await db.commit()
    await db.refresh(new_discussion)
    
    response = DiscussionResponse.model_validate(new_discussion)
    response.user_username = current_user.username
    return response


@router.get("/discussions", response_model=List[DiscussionResponse])
async def list_discussions(
    note_id: Optional[str] = None,
    text_id: Optional[int] = None,
    parent_id: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db)
):
    """获取讨论列表 - 优化N+1查询"""
    query = select(Discussion).options(joinedload(Discussion.user))
    
    if note_id:
        query = query.where(Discussion.note_id == note_id)
    if text_id:
        query = query.where(Discussion.text_id == text_id)
    if parent_id:
        query = query.where(Discussion.parent_id == parent_id)
    else:
        query = query.where(Discussion.parent_id.is_(None))  # 只获取顶级讨论
    
    query = query.order_by(desc(Discussion.created_at)).limit(limit)
    
    result = await db.execute(query)
    discussions = result.unique().scalars().all()
    
    # 批量获取回复
    disc_ids = [disc.id for disc in discussions]
    if disc_ids:
        replies_result = await db.execute(
            select(Discussion)
            .options(joinedload(Discussion.user))
            .where(Discussion.parent_id.in_(disc_ids))
        )
        replies_list = replies_result.unique().scalars().all()
        
        # 按parent_id分组回复
        replies_by_parent = {}
        for reply in replies_list:
            if reply.parent_id not in replies_by_parent:
                replies_by_parent[reply.parent_id] = []
            replies_by_parent[reply.parent_id].append(reply)
    else:
        replies_by_parent = {}
    
    # 构建响应
    response_list = []
    for disc in discussions:
        response = DiscussionResponse.model_validate(disc)
        response.user_username = disc.user.username if disc.user else None
        
        # 添加回复
        replies = replies_by_parent.get(disc.id, [])
        response.replies = [
            DiscussionResponse(
                **DiscussionResponse.model_validate(r).model_dump(),
                user_username=r.user.username if r.user else None
            )
            for r in replies
        ]
        
        response_list.append(response)
    
    return response_list


@router.post("/discussions/{discussion_id}/like")
async def like_discussion(
    discussion_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """点赞讨论"""
    result = await db.execute(select(Discussion).where(Discussion.id == discussion_id))
    discussion = result.scalar_one_or_none()
    
    if not discussion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="讨论不存在"
        )
    
    discussion.like_count += 1
    await db.commit()
    
    return {"message": "点赞成功", "like_count": discussion.like_count}


