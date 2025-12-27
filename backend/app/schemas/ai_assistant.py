"""AI智慧学伴 Schemas"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class AIConversationBase(BaseModel):
    """AI对话基础 Schema"""
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1)
    session_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class AIConversationCreate(AIConversationBase):
    """创建AI对话"""
    pass


class AIConversationResponse(AIConversationBase):
    """AI对话响应"""
    id: str
    user_id: str
    session_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class AIQueryRequest(BaseModel):
    """AI查询请求"""
    question: str = Field(..., min_length=1)
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None  # 上下文信息：当前操作的文本、版本等


class AIQueryResponse(BaseModel):
    """AI查询响应"""
    answer: str
    session_id: str
    similar_cases: List[Dict[str, Any]] = []  # 相似案例
    suggestions: List[str] = []  # 操作建议
    metadata: Optional[Dict[str, Any]] = None


class AICaseBase(BaseModel):
    """AI案例基础 Schema"""
    title: str = Field(..., min_length=1, max_length=200)
    question: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1)
    keywords: Optional[str] = None
    category: Optional[str] = None


class AICaseCreate(AICaseBase):
    """创建AI案例"""
    pass


class AICaseResponse(AICaseBase):
    """AI案例响应"""
    id: int
    usage_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class TTSRequest(BaseModel):
    """TTS语音合成请求"""
    text: str = Field(..., min_length=1)
    speed: float = Field(default=1.0, ge=0.5, le=2.0)  # 语速
    voice: str = Field(default="default")  # 音色


class TTSResponse(BaseModel):
    """TTS语音合成响应"""
    audio_url: str
    duration: float  # 音频时长（秒）

