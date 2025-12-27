"""版本管理模型"""
from datetime import datetime

from sqlalchemy import (
    Column, String, Integer, Text,
    DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship

from app.db.base import Base


class Version(Base):
    """版本模型 - 用于版本谱系图"""
    __tablename__ = "versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(
        Integer, ForeignKey("documents.id"),
        nullable=False, index=True
    )
    version_name = Column(String(200), nullable=False)
    version_type = Column(String(50))
    era = Column(String(100))
    region = Column(String(100))
    publisher = Column(String(200))
    publish_date = Column(String(50))
    image_url = Column(String(500))
    extra_metadata = Column(JSON)
    influence_score = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship(
        "Document", back_populates="versions"
    )
    version_relations = relationship(
        "VersionRelation",
        foreign_keys="VersionRelation.source_version_id",
        back_populates="source_version"
    )
    target_relations = relationship(
        "VersionRelation",
        foreign_keys="VersionRelation.target_version_id",
        back_populates="target_version"
    )


class VersionRelation(Base):
    """版本关系模型 - 用于知识图谱中的边"""
    __tablename__ = "version_relations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_version_id = Column(
        Integer, ForeignKey("versions.id"),
        nullable=False, index=True
    )
    target_version_id = Column(
        Integer, ForeignKey("versions.id"),
        nullable=False, index=True
    )
    relation_type = Column(String(50))
    strength = Column(Integer, default=1)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    source_version = relationship(
        "Version",
        foreign_keys=[source_version_id],
        back_populates="version_relations"
    )
    target_version = relationship(
        "Version",
        foreign_keys=[target_version_id],
        back_populates="target_relations"
    )
