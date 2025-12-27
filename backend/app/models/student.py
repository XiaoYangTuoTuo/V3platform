from sqlalchemy import Column, String, Integer, DateTime
from datetime import datetime
from app.db.base import Base

class Student(Base):
    """学生模型"""
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100))
    class_name = Column(String(100)) # e.g. "2023级古代文学"
    created_at = Column(DateTime, default=datetime.utcnow)
