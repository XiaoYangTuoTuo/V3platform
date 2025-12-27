from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class User(Base):
    """用户模型"""
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    role = Column(String(20), default="student")  # admin/teacher/student
    avatar = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    collation_records = relationship("CollationRecord", back_populates="user", cascade="all, delete-orphan")
    points = relationship("UserPoint", back_populates="user", cascade="all, delete-orphan")
    annotations = relationship("Annotation", back_populates="user", cascade="all, delete-orphan")
    notes = relationship("Note", back_populates="user", cascade="all, delete-orphan")
    discussions = relationship("Discussion", back_populates="user", cascade="all, delete-orphan")
    ai_conversations = relationship("AIConversation", back_populates="user", cascade="all, delete-orphan")
    learning_records = relationship("LearningRecord", back_populates="user", cascade="all, delete-orphan")
    interventions_sent = relationship("TeacherIntervention", foreign_keys="TeacherIntervention.teacher_id", back_populates="teacher", cascade="all, delete-orphan")
    interventions_received = relationship("TeacherIntervention", foreign_keys="TeacherIntervention.student_id", back_populates="student", cascade="all, delete-orphan")
    badges_earned = relationship("UserBadge", back_populates="user", cascade="all, delete-orphan")
