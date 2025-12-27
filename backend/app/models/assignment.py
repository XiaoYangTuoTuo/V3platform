from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from datetime import datetime
from app.db.base import Base

class Assignment(Base):
    """作业模型"""
    __tablename__ = "assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, comment="作业标题")
    description = Column(Text, nullable=True, comment="作业描述")
    due_date = Column(DateTime, nullable=True, comment="截止日期")
    
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, comment="所属课程")
    
    created_at = Column(DateTime, default=datetime.utcnow)
