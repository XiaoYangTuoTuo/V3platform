"""典籍共读模型"""
from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Annotation(Base):
    """批注模型"""
    __tablename__ = "annotations"
    
    id = Column(String(36), primary_key=True)
    text_id = Column(Integer, ForeignKey("texts.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    color = Column(String(20), default="#FFD700")  # 批注颜色，区分不同用户
    is_public = Column(Boolean, default=True)  # 是否公开
    quality_score = Column(Integer, default=0)  # 质量评分（教师评分）
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    text = relationship("Text", back_populates="annotations_list")
    user = relationship("User", back_populates="annotations")


class Note(Base):
    """笔记模型"""
    __tablename__ = "notes"
    
    id = Column(String(36), primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    tags = Column(String(500))  # 标签，逗号分隔
    is_public = Column(Boolean, default=False)  # 是否公开
    like_count = Column(Integer, default=0)  # 点赞数
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    document = relationship("Document", back_populates="notes")
    user = relationship("User", back_populates="notes")
    discussions = relationship("Discussion", back_populates="note", cascade="all, delete-orphan")


class Discussion(Base):
    """讨论模型"""
    __tablename__ = "discussions"
    
    id = Column(String(36), primary_key=True)
    note_id = Column(String(36), ForeignKey("notes.id"), nullable=True, index=True)
    text_id = Column(Integer, ForeignKey("texts.id"), nullable=True, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    parent_id = Column(String(36), ForeignKey("discussions.id"), nullable=True)  # 回复的父讨论
    content = Column(Text, nullable=False)
    like_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    note = relationship("Note", back_populates="discussions")
    text = relationship("Text", back_populates="discussions")
    user = relationship("User", back_populates="discussions")
    parent = relationship("Discussion", remote_side=[id], backref="replies")

