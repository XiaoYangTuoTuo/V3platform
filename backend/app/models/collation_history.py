"""校勘记录历史模型"""
from sqlalchemy import Column, String, Integer, Text as TextType, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class CollationRecordHistory(Base):
    """校勘记录历史版本"""
    __tablename__ = "collation_record_history"
    
    id = Column(String(36), primary_key=True)
    collation_record_id = Column(String(36), ForeignKey("collation_records.id"), nullable=False, index=True)
    content = Column(TextType, nullable=False)  # 历史版本内容
    version_number = Column(Integer, nullable=False)  # 版本号
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)  # 创建该版本的用户
    
    # 关系
    collation_record = relationship("CollationRecord", back_populates="history_versions")

