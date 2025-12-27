from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List, Dict, Any
from uuid import uuid4
from datetime import datetime
import difflib
from app.db.session import get_db
from app.schemas.collation import CollationRecordCreate, CollationRecordResponse, UserPointCreate, UserPointResponse
from app.schemas.collation_history import CollationRecordHistoryResponse
from app.models.collation import CollationRecord
from app.models.collation_history import CollationRecordHistory
from app.models.points import UserPoint
from app.models.document import Text, Document
from app.models.version import Version
from app.api.deps import get_current_user
from app.models.user import User
from pydantic import BaseModel

router = APIRouter()


class TextCompareRequest(BaseModel):
    """文本对比请求"""
    text1_id: int
    text2_id: int
    compare_level: str = "word"  # "char" or "word"


class DiffResult(BaseModel):
    """差异结果"""
    type: str  # "equal", "delete", "insert", "replace"
    content: str
    old_content: str = ""
    new_content: str = ""


class TextCompareResponse(BaseModel):
    """文本对比响应"""
    text1: Dict[str, Any]
    text2: Dict[str, Any]
    diffs: List[DiffResult]


@router.post("/", response_model=CollationRecordResponse, status_code=status.HTTP_201_CREATED)
async def create_collation(
    record_data: CollationRecordCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建校勘记录"""
    # 验证文本是否存在
    result = await db.execute(select(Text).where(Text.id == record_data.text_id))
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文本不存在"
        )
    
    # 检查是否已存在该文本的校勘记录
    existing_result = await db.execute(
        select(CollationRecord).where(
            CollationRecord.text_id == record_data.text_id,
            CollationRecord.user_id == current_user.id
        )
    )
    existing_record = existing_result.scalar_one_or_none()
    
    if existing_record:
        # 保存旧版本到历史
        history_record = CollationRecordHistory(
            id=str(uuid4()),
            collation_record_id=existing_record.id,
            content=existing_record.content,
            version_number=existing_record.version,
            created_by=current_user.id
        )
        db.add(history_record)
        
        # 更新现有记录
        existing_record.content = record_data.content
        existing_record.version += 1
        existing_record.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(existing_record)
        
        return CollationRecordResponse.model_validate(existing_record)
    else:
        # 创建新的校勘记录
        new_record = CollationRecord(
            id=str(uuid4()),
            text_id=record_data.text_id,
            user_id=current_user.id,
            content=record_data.content,
            type=record_data.type,
            visibility=record_data.visibility,
            version=1
        )
        db.add(new_record)
        
        # 增加积分
        point_record = UserPoint(
            id=str(uuid4()),
            user_id=current_user.id,
            action_type="create_collation",
            points=10
        )
        db.add(point_record)
        
        await db.commit()
        await db.refresh(new_record)
        
        return CollationRecordResponse.model_validate(new_record)


@router.get("/", response_model=List[CollationRecordResponse])
async def list_collations(
    text_id: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """获取文本的所有校勘记录"""
    result = await db.execute(
        select(CollationRecord)
        .where(CollationRecord.text_id == text_id)
        .where(CollationRecord.visibility == "public")
        .order_by(CollationRecord.created_at.desc())
    )
    records = result.scalars().all()
    
    return [CollationRecordResponse.model_validate(r) for r in records]


@router.get("/my", response_model=List[CollationRecordResponse])
async def get_my_collations(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取当前用户的所有校勘记录"""
    result = await db.execute(
        select(CollationRecord)
        .where(CollationRecord.user_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .order_by(CollationRecord.created_at.desc())
    )
    records = result.scalars().all()
    
    return [CollationRecordResponse.model_validate(r) for r in records]


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_collation(
    record_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除校勘记录"""
    result = await db.execute(
        select(CollationRecord).where(CollationRecord.id == record_id)
    )
    record = result.scalar_one_or_none()
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="校勘记录不存在"
        )
    
    # 只能删除自己的记录，或管理员可删除所有
    if record.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限删除该记录"
        )
    
    await db.delete(record)
    await db.commit()


@router.post("/points", response_model=UserPointResponse, status_code=status.HTTP_201_CREATED)
async def add_user_point(
    point_data: UserPointCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """手动添加积分（仅用于测试或特殊场景）"""
    new_point = UserPoint(
        id=str(uuid4()),
        user_id=current_user.id,
        action_type=point_data.action_type,
        points=point_data.points
    )
    db.add(new_point)
    await db.commit()
    await db.refresh(new_point)
    
    return UserPointResponse.model_validate(new_point)


@router.post("/compare", response_model=TextCompareResponse)
async def compare_texts(
    request: TextCompareRequest,
    db: AsyncSession = Depends(get_db)
):
    """文本对比工具 - 使用difflib进行文本比对"""
    # 获取两个文本
    result1 = await db.execute(select(Text).where(Text.id == request.text1_id))
    text1 = result1.scalar_one_or_none()
    
    result2 = await db.execute(select(Text).where(Text.id == request.text2_id))
    text2 = result2.scalar_one_or_none()
    
    if not text1 or not text2:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文本不存在"
        )
    
    # 获取文本内容
    content1 = text1.content
    content2 = text2.content
    
    # 根据对比级别进行分割
    if request.compare_level == "word":
        seq1 = content1.split()
        seq2 = content2.split()
    else:  # char level
        seq1 = list(content1)
        seq2 = list(content2)
    
    # 使用difflib进行比对
    diff = difflib.SequenceMatcher(None, seq1, seq2)
    opcodes = diff.get_opcodes()
    
    # 构建差异结果
    diffs = []
    for op, i1, i2, j1, j2 in opcodes:
        if op == "equal":
            content = " ".join(seq1[i1:i2]) if request.compare_level == "word" else "".join(seq1[i1:i2])
            diffs.append(DiffResult(type="equal", content=content))
        elif op == "delete":
            old_content = " ".join(seq1[i1:i2]) if request.compare_level == "word" else "".join(seq1[i1:i2])
            diffs.append(DiffResult(type="delete", content=old_content, old_content=old_content))
        elif op == "insert":
            new_content = " ".join(seq2[j1:j2]) if request.compare_level == "word" else "".join(seq2[j1:j2])
            diffs.append(DiffResult(type="insert", content=new_content, new_content=new_content))
        elif op == "replace":
            old_content = " ".join(seq1[i1:i2]) if request.compare_level == "word" else "".join(seq1[i1:i2])
            new_content = " ".join(seq2[j1:j2]) if request.compare_level == "word" else "".join(seq2[j1:j2])
            diffs.append(DiffResult(type="replace", content=f"{old_content} → {new_content}", 
                                   old_content=old_content, new_content=new_content))
    
    return TextCompareResponse(
        text1={"id": text1.id, "content": text1.content, "chapter": text1.chapter},
        text2={"id": text2.id, "content": text2.content, "chapter": text2.chapter},
        diffs=diffs
    )


@router.get("/versions/{document_id}", response_model=List[Dict[str, Any]])
async def get_document_versions(
    document_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取文献的所有版本"""
    # 验证文献是否存在
    result = await db.execute(select(Document).where(Document.id == document_id))
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文献不存在"
        )
    
    # 获取版本列表
    result = await db.execute(
        select(Version).where(Version.document_id == document_id)
    )
    versions = result.scalars().all()
    
    return [{
        "id": v.id,
        "version_name": v.version_name,
        "version_type": v.version_type,
        "era": v.era,
        "region": v.region,
        "image_url": v.image_url
    } for v in versions]


@router.get("/{record_id}/history", response_model=List[CollationRecordHistoryResponse])
async def get_collation_history(
    record_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取校勘记录的历史版本"""
    # 验证记录是否存在且属于当前用户
    result = await db.execute(select(CollationRecord).where(CollationRecord.id == record_id))
    record = result.scalar_one_or_none()
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="校勘记录不存在"
        )
    
    if record.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限查看该记录的历史"
        )
    
    # 获取历史版本
    history_result = await db.execute(
        select(CollationRecordHistory)
        .where(CollationRecordHistory.collation_record_id == record_id)
        .order_by(desc(CollationRecordHistory.version_number))
    )
    history_records = history_result.scalars().all()
    
    return [CollationRecordHistoryResponse.model_validate(h) for h in history_records]


@router.post("/{record_id}/restore/{history_id}", response_model=CollationRecordResponse)
async def restore_collation_from_history(
    record_id: str,
    history_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """从历史版本恢复校勘记录"""
    # 验证记录
    record_result = await db.execute(select(CollationRecord).where(CollationRecord.id == record_id))
    record = record_result.scalar_one_or_none()
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="校勘记录不存在"
        )
    
    if record.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限恢复该记录"
        )
    
    # 获取历史版本
    history_result = await db.execute(
        select(CollationRecordHistory).where(CollationRecordHistory.id == history_id)
    )
    history_record = history_result.scalar_one_or_none()
    
    if not history_record or history_record.collation_record_id != record_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="历史版本不存在"
        )
    
    # 保存当前版本到历史
    current_history = CollationRecordHistory(
        id=str(uuid4()),
        collation_record_id=record_id,
        content=record.content,
        version_number=record.version,
        created_by=current_user.id
    )
    db.add(current_history)
    
    # 恢复历史版本内容
    record.content = history_record.content
    record.version += 1
    record.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(record)
    
    return CollationRecordResponse.model_validate(record)
