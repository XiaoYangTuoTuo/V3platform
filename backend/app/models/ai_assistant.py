"""AI智慧学伴模型"""
from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class AIConversation(Base):
    """AI对话记录模型"""
    __tablename__ = "ai_conversations"
    
    id = Column(String(36), primary_key=True)
    user_id=Column(String(36),ForeignKey("users.id"),nullable=False,index=True)
    session_id=Column(String(36), nullable=False, index=True)  # 会话ID
    role = Column(String(20), nullable=False)  # user 或 assistant
    content = Column(Text, nullable=False)
    extra_metadata = Column(JSON)  # 扩展信息：相似案例、推荐资源等
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="ai_conversations")


class AICase(Base):
    """AI案例库模型 - 用于TF-IDF检索"""
    __tablename__ = "ai_cases"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    question = Column(Text, nullable=False)  # 问题描述
    answer = Column(Text, nullable=False)  # 回答内容
    keywords = Column(String(500))  # 关键词，用于检索
    category = Column(String(50))  # 分类：校勘、版本、目录等
    usage_count = Column(Integer, default=0)  # 使用次数
    created_at = Column(DateTime, default=datetime.utcnow)

