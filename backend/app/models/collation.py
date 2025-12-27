from sqlalchemy import Column, String, Integer, Text as TextType, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class CollationRecord(Base):
    """校勘记录模型"""
    __tablename__ = "collation_records"
    
    id = Column(String(36), primary_key=True)
    text_id = Column(Integer, ForeignKey("texts.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    content = Column(TextType, nullable=False)
    type = Column(String(50), default="note")
    visibility = Column(String(20), default="public")
    version = Column(Integer, default=1)  # 当前版本号
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    text = relationship("Text", back_populates="annotations")
    user = relationship("User", back_populates="collation_records")
    history_versions = relationship("CollationRecordHistory", back_populates="collation_record", cascade="all, delete-orphan")
