from datetime import datetime
from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship

from app.db.base import Base


class AIConversation(Base):
    """
    AI对话记录表
    """
    __tablename__ = "ai_conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        String(36), ForeignKey("users.id"),
        nullable=False, index=True
    )
    message = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User", back_populates="ai_conversations")

    def __repr__(self):
        return f"<AIConversation {self.id}: user={self.user_id}>"
