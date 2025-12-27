"""学情分析 API"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, desc
from sqlalchemy.orm import selectinload, joinedload
from typing import List, Optional
from datetime import datetime, timedelta
from uuid import uuid4
from app.db.session import get_db
from app.schemas.analytics import (
    LearningRecordCreate, LearningRecordResponse,
    TeacherInterventionCreate, TeacherInterventionResponse,
    AnalyticsSummary, StudentAnalytics, PointsLeaderboard
)
from app.models.analytics import LearningRecord, TeacherIntervention
from app.models.user import User
from app.models.collation import CollationRecord
from app.models.points import UserPoint
from app.models.badge import UserBadge
from app.api.deps import get_current_user, require_teacher

router = APIRouter()


@router.post("/records", response_model=LearningRecordResponse, status_code=status.HTTP_201_CREATED)
async def create_learning_record(
    record_data: LearningRecordCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建学习记录"""
    new_record = LearningRecord(
        id=str(uuid4()),
        user_id=current_user.id,
        **record_data.model_dump()
    )
    db.add(new_record)
    await db.commit()
    await db.refresh(new_record)
    
    return LearningRecordResponse.model_validate(new_record)


@router.get("/summary", response_model=AnalyticsSummary)
async def get_analytics_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher)
):
    """获取学情分析摘要（教师）"""
    # 统计学生总数和活跃学生
    total_students_result = await db.execute(
        select(func.count(User.id)).where(User.role == "student")
    )
    total_students = total_students_result.scalar() or 0
    
    # 活跃学生（最近7天有活动的学生）
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    active_students_result = await db.execute(
        select(func.count(func.distinct(LearningRecord.user_id)))
        .where(LearningRecord.created_at >= seven_days_ago)
    )
    active_students = active_students_result.scalar() or 0
    
    # 完成率（有校勘记录的学生比例）
    students_with_collations_result = await db.execute(
        select(func.count(func.distinct(CollationRecord.user_id)))
    )
    students_with_collations = students_with_collations_result.scalar() or 0
    completion_rate = (students_with_collations / total_students * 100) if total_students > 0 else 0
    
    # 错误率（失败记录占比）
    error_records_result = await db.execute(
        select(func.count(LearningRecord.id)).where(LearningRecord.success == 0)
    )
    total_records_result = await db.execute(select(func.count(LearningRecord.id)))
    error_count = error_records_result.scalar() or 0
    total_records = total_records_result.scalar() or 1
    error_rate = (error_count / total_records * 100)
    
    # 平均积分
    avg_points_result = await db.execute(
        select(func.coalesce(func.sum(UserPoint.points), 0))
    )
    total_points = avg_points_result.scalar() or 0
    average_points = total_points / total_students if total_students > 0 else 0
    
    # 近期活动
    recent_records_result = await db.execute(
        select(LearningRecord)
        .order_by(desc(LearningRecord.created_at))
        .limit(10)
    )
    recent_records = recent_records_result.scalars().all()
    recent_activities = [
        {
            "id": r.id,
            "user_id": r.user_id,
            "action_type": r.action_type,
            "created_at": r.created_at.isoformat()
        }
        for r in recent_records
    ]
    
    return AnalyticsSummary(
        total_students=total_students,
        active_students=active_students,
        completion_rate=round(completion_rate, 2),
        error_rate=round(error_rate, 2),
        average_points=round(average_points, 2),
        recent_activities=recent_activities
    )


@router.get("/students/{user_id}", response_model=StudentAnalytics)
async def get_student_analytics(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher)
):
    """获取学生学情分析"""
    # 验证用户存在且是学生
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    
    if not user or user.role != "student":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="学生不存在"
        )
    
    # 统计校勘记录数
    collations_result = await db.execute(
        select(func.count(CollationRecord.id)).where(CollationRecord.user_id == user_id)
    )
    total_collations = collations_result.scalar() or 0
    
    # 统计积分
    points_result = await db.execute(
        select(func.coalesce(func.sum(UserPoint.points), 0)).where(UserPoint.user_id == user_id)
    )
    total_points = points_result.scalar() or 0
    
    # 完成率和错误率
    records_result = await db.execute(
        select(LearningRecord).where(LearningRecord.user_id == user_id)
    )
    records = records_result.scalars().all()
    
    total_records = len(records)
    success_records = sum(1 for r in records if r.success == 1)
    completion_rate = (success_records / total_records * 100) if total_records > 0 else 0
    error_rate = ((total_records - success_records) / total_records * 100) if total_records > 0 else 0
    
    # 最近活动
    recent_records_result = await db.execute(
        select(LearningRecord)
        .where(LearningRecord.user_id == user_id)
        .order_by(desc(LearningRecord.created_at))
        .limit(10)
    )
    recent_actions = [LearningRecordResponse.model_validate(r) for r in recent_records_result.scalars().all()]
    
    # 徽章数
    badges_result = await db.execute(
        select(func.count(UserBadge.id)).where(UserBadge.user_id == user_id)
    )
    badges_count = badges_result.scalar() or 0
    
    return StudentAnalytics(
        user_id=user_id,
        username=user.username,
        total_collations=total_collations,
        total_points=total_points,
        completion_rate=round(completion_rate, 2),
        error_rate=round(error_rate, 2),
        recent_actions=recent_actions,
        badges_count=badges_count
    )


@router.post("/interventions", response_model=TeacherInterventionResponse, status_code=status.HTTP_201_CREATED)
async def create_intervention(
    intervention_data: TeacherInterventionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher)
):
    """创建教学干预"""
    new_intervention = TeacherIntervention(
        id=str(uuid4()),
        teacher_id=current_user.id,
        **intervention_data.model_dump()
    )
    db.add(new_intervention)
    await db.commit()
    await db.refresh(new_intervention)
    
    return TeacherInterventionResponse.model_validate(new_intervention)


@router.get("/interventions", response_model=List[TeacherInterventionResponse])
async def list_interventions(
    student_id: Optional[str] = None,
    is_read: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取教学干预列表"""
    query = select(TeacherIntervention)
    
    if current_user.role == "student":
        query = query.where(TeacherIntervention.student_id == current_user.id)
    elif student_id:
        query = query.where(TeacherIntervention.student_id == student_id)
    
    if is_read is not None:
        query = query.where(TeacherIntervention.is_read == is_read)
    
    query = query.order_by(desc(TeacherIntervention.created_at))
    
    result = await db.execute(query)
    interventions = result.scalars().all()
    
    return [TeacherInterventionResponse.model_validate(i) for i in interventions]


@router.get("/leaderboard", response_model=List[PointsLeaderboard])
async def get_leaderboard(
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """获取积分排行榜 - 优化N+1查询"""
    # 统计每个用户的总积分
    points_result = await db.execute(
        select(
            UserPoint.user_id,
            func.sum(UserPoint.points).label("total_points")
        )
        .group_by(UserPoint.user_id)
        .order_by(desc("total_points"))
        .limit(limit)
    )
    points_data = points_result.all()
    
    if not points_data:
        return []
    
    # 批量获取用户ID列表
    user_ids = [user_id for user_id, _ in points_data]
    
    # 批量加载用户信息
    users_result = await db.execute(
        select(User).where(User.id.in_(user_ids))
    )
    users_dict = {user.id: user for user in users_result.scalars().all()}
    
    # 批量加载徽章信息
    badges_result = await db.execute(
        select(UserBadge.user_id, UserBadge.badge_id)
        .where(UserBadge.user_id.in_(user_ids))
    )
    badges_dict = {}
    for user_id, badge_id in badges_result.all():
        if user_id not in badges_dict:
            badges_dict[user_id] = []
        badges_dict[user_id].append(badge_id)
    
    # 构建排行榜
    leaderboard = []
    for rank, (user_id, total_points) in enumerate(points_data, start=1):
        user = users_dict.get(user_id)
        if user:
            leaderboard.append(PointsLeaderboard(
                user_id=user_id,
                username=user.username,
                total_points=total_points or 0,
                rank=rank,
                badges=badges_dict.get(user_id, [])
            ))
    
    return leaderboard


