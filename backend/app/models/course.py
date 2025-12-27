from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from datetime import datetime
from sqlalchemy.orm import relationship
from app.db.base import Base

class Course(Base):
    """课程模型"""
    __tablename__ = "courses"
    
    id = Column(Integer, primary_key=True, index=True)
    course_code = Column(String(50), unique=True, index=True, nullable=False, comment="课程代码")
    name = Column(String(100), nullable=False, comment="课程名称")
    description = Column(Text, nullable=True, comment="课程描述")
    term = Column(String(50), nullable=True, comment="学期, 如 2024 Spring")
    
    # 关联教师 (简单起见，这里假设teacher是User表中的一个用户)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Relationships
    # teacher = relationship("User", back_populates="courses") # 需要在User模型中也添加反向关系，或者先不加反向
    
    created_at = Column(DateTime, default=datetime.utcnow)
