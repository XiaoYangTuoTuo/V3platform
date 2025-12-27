"""学情分析 Schemas"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime, date


class LearningRecordBase(BaseModel):
    """学习记录基础 Schema"""
    action_type: str
    resource_id: Optional[str] = None
    resource_type: Optional[str] = None
    duration: int = Field(default=0, ge=0)
    error_count: int = Field(default=0, ge=0)
    success: int = Field(default=1, ge=0, le=1)
    metadata: Optional[Dict[str, Any]] = None


class LearningRecordCreate(LearningRecordBase):
    """创建学习记录"""
    pass


class LearningRecordResponse(LearningRecordBase):
    """学习记录响应"""
    id: str
    user_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class TeacherInterventionBase(BaseModel):
    """教学干预基础 Schema"""
    student_id: str
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    resource_link: Optional[str] = None


class TeacherInterventionCreate(TeacherInterventionBase):
    """创建教学干预"""
    pass


class TeacherInterventionResponse(TeacherInterventionBase):
    """教学干预响应"""
    id: str
    teacher_id: str
    is_read: int
    created_at: datetime
    teacher_username: Optional[str] = None
    
    class Config:
        from_attributes = True


class AnalyticsSummary(BaseModel):
    """学情分析摘要"""
    total_students: int
    active_students: int
    completion_rate: float  # 完成率
    error_rate: float  # 错误率
    average_points: float  # 平均积分
    recent_activities: List[Dict[str, Any]] = []


class StudentAnalytics(BaseModel):
    """学生学情分析"""
    user_id: str
    username: str
    total_collations: int
    total_points: int
    completion_rate: float
    error_rate: float
    recent_actions: List[LearningRecordResponse] = []
    badges_count: int = 0


class PointsLeaderboard(BaseModel):
    """积分排行榜"""
    user_id: str
    username: str
    total_points: int
    rank: int
    badges: List[str] = []

