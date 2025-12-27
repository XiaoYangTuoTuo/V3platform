from sqlalchemy import Column, Integer, String, Text as TextType, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Document(Base):
    """文献模型"""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    parent_id = Column(Integer, ForeignKey("documents.id"), nullable=True)
    title = Column(String(500), nullable=False, index=True)
    author = Column(String(200))
    dynasty = Column(String(100))
    version = Column(String(200))
    description = Column(TextType)
    cover_image = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    texts = relationship("Text", back_populates="document", cascade="all, delete-orphan")
    parent = relationship("Document", remote_side=[id], backref="children")
    versions = relationship("Version", back_populates="document", cascade="all, delete-orphan")
    notes = relationship("Note", back_populates="document", cascade="all, delete-orphan")


class Text(Base):
    """文本内容模型"""
    __tablename__ = "texts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False, index=True)
    chapter = Column(String(200))
    sentence_index = Column(Integer)
    content = Column(TextType, nullable=False)
    collation_notes = Column(TextType)
    
    # 关系
    document = relationship("Document", back_populates="texts")
    annotations = relationship("CollationRecord", back_populates="text", cascade="all, delete-orphan")
    annotations_list = relationship("Annotation", back_populates="text", cascade="all, delete-orphan")
    discussions = relationship("Discussion", back_populates="text", cascade="all, delete-orphan")
