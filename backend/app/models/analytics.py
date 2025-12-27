"""学情分析模型"""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class LearningRecord(Base):
    """学习记录模型"""
    __tablename__ = "learning_records"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    action_type = Column(String(50), nullable=False)  # 操作类型：collation, reading, discussion等
    resource_id = Column(String(50))  # 资源ID
    resource_type = Column(String(50))  # 资源类型：document, text, note等
    duration = Column(Integer, default=0)  # 持续时间（秒）
    error_count = Column(Integer, default=0)  # 错误次数
    success = Column(Integer, default=1)  # 是否成功：1成功，0失败
    extra_metadata = Column(JSON)  # 扩展信息
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # 关系
    user = relationship("User", back_populates="learning_records")


class TeacherIntervention(Base):
    """教学干预模型"""
    __tablename__ = "teacher_interventions"
    
    id = Column(String(36), primary_key=True)
    teacher_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    resource_link = Column(String(500))  # 资源链接
    is_read = Column(Integer, default=0)  # 是否已读：0未读，1已读
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    teacher = relationship("User", foreign_keys=[teacher_id], back_populates="interventions_sent")
    student = relationship("User", foreign_keys=[student_id], back_populates="interventions_received")

