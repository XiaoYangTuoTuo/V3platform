from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import Query
from pydantic import BaseModel, Field
import json
import logging

from sse_starlette.sse import EventSourceResponse

from app.api.deps import get_current_user
from app.models.user import User
from app.services.ai_service import ai_service
from app.db.session import get_db
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

router = APIRouter()


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str = Field(
        ..., min_length=1, max_length=2000, description="用户消息"
    )
    history: List[ChatMessage] = Field(
        default_factory=list, description="对话历史"
    )


class ChatResponse(BaseModel):
    message: str
    response: str


class SuggestionResponse(BaseModel):
    suggestions: List[dict]


class AudioItem(BaseModel):
    id: str
    title: str
    author: str
    duration: str
    url: str
    category: Optional[str] = None


class AudioListResponse(BaseModel):
    audio_list: List[AudioItem]


class ConversationHistory(BaseModel):
    id: int
    user_id: str
    message: str
    response: str
    created_at: datetime


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    AI对话接口（非流式）
    """
    try:
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.history
        ]

        response_text = ""
        for chunk in ai_service.generate_response(
            message=request.message,
            history=history,
            _user_id=current_user.id,
        ):
            response_text += chunk

        return ChatResponse(
            message=request.message,
            response=response_text,
        )
    except Exception as e:
        logger.error("AI chat error: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI服务错误: {str(e)}",
        )


@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    """
    AI对话流式接口（SSE）
    """

    async def generate():
        try:
            history_list = [
                {"role": msg.role, "content": msg.content}
                for msg in request.history
            ]
            message = request.message

            stream_count = 0
            stream_total_length = 0
            for chunk in ai_service.generate_response(
                message=request.message,
                history=history_list,
                _user_id=current_user.id,
            ):
                stream_count += 1
                stream_total_length += len(chunk)
                logger.info(f"Stream chunk {stream_count}: {len(chunk)} chars, total: {stream_total_length} chars")
                logger.debug(f"Stream content: {chunk[:50]}...")
                yield {"data": json.dumps({"content": chunk, "done": False})}

            logger.info(f"Stream response completed: total chunks: {stream_count}, total length: {stream_total_length} chars")
            yield {"data": json.dumps({"content": "", "done": True})}
        except Exception as e:
            logger.error("AI chat stream error: %s", e)
            yield {"data": json.dumps({"error": str(e), "done": True})}

    # 配置EventSourceResponse，确保完整传输
    return EventSourceResponse(
        generate(),
        headers={
            "Content-Type": "text/event-stream",
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # 禁用nginx缓冲
            "Connection": "keep-alive",
            "Transfer-Encoding": "chunked",
            "Access-Control-Allow-Origin": "http://localhost:5173",
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Allow-Headers": "Content-Type, Authorization"
        },
        ping=60  # 每60秒发送一个ping，保持连接活跃
    )


@router.get("/suggestions", response_model=SuggestionResponse)
async def get_suggestions(
    current_user: User = Depends(get_current_user),
):
    """
    获取快捷问题建议
    """
    suggestions = ai_service.get_suggestions()
    return SuggestionResponse(suggestions=suggestions)


@router.get("/audio/list", response_model=AudioListResponse)
async def get_audio_list(
    current_user: User = Depends(get_current_user),
):
    """
    获取音频资源列表
    """
    audio_list = ai_service.get_audio_list()
    return AudioListResponse(audio_list=audio_list)


@router.get("/history")
async def get_conversation_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    获取用户的对话历史
    """
    from app.models.ai_conversation import AIConversation

    conversations = (
        db.query(AIConversation)
        .filter(AIConversation.user_id == current_user.id)
        .order_by(AIConversation.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "conversations": [
            {
                "id": c.id,
                "message": c.message,
                "response": c.response,
                "created_at": c.created_at.isoformat(),
            }
            for c in conversations
        ],
        "total": len(conversations),
    }


@router.delete("/history")
async def clear_conversation_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    清空用户的对话历史
    """
    from app.models.ai_conversation import AIConversation

    db.query(AIConversation).filter(
        AIConversation.user_id == current_user.id
    ).delete()
    db.commit()

    return {"message": "对话历史已清空"}
