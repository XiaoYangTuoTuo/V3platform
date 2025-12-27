"""AI智慧学伴 API"""
from fastapi import APIRouter, Depends, status
from fastapi import Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List, Optional, Dict, Any
from uuid import uuid4
import re

from app.db.session import get_db
from app.schemas.ai_assistant import (
    AIConversationResponse,
    AIQueryRequest,
    AIQueryResponse,
    AICaseCreate,
    AICaseResponse,
    TTSRequest,
    TTSResponse,
)
from app.models.ai_assistant import AIConversation, AICase
from app.api.deps import get_current_user, get_current_admin
from app.models.user import User

router = APIRouter()


def calculate_tfidf_similarity(
    query: str, cases: List[AICase]
) -> List[Dict[str, Any]]:
    """简单的TF-IDF相似度计算（简化版）"""
    query_words = set(re.findall(r'\w+', query.lower()))

    similarities = []
    for case in cases:
        case_words = set(
            re.findall(
                r'\w+',
                (case.question + " " + (case.keywords or "")).lower()
            )
        )

        if not query_words or not case_words:
            similarity = 0
        else:
            intersection = query_words.intersection(case_words)
            union = query_words.union(case_words)
            similarity = len(intersection) / len(union) if union else 0

        similarities.append({
            "case": case,
            "similarity": similarity
        })

    similarities.sort(key=lambda x: x["similarity"], reverse=True)
    return similarities[:5]


@router.post("/query", response_model=AIQueryResponse)
async def ai_query(
    request: AIQueryRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """AI智能问答"""
    session_id = request.session_id or str(uuid4())

    user_message = AIConversation(
        id=str(uuid4()),
        user_id=current_user.id,
        session_id=session_id,
        role="user",
        content=request.question
    )
    db.add(user_message)

    result = await db.execute(select(AICase))
    all_cases = result.scalars().all()

    similar_cases_data = calculate_tfidf_similarity(
        request.question, all_cases
    )

    if similar_cases_data and similar_cases_data[0]["similarity"] > 0.1:
        best_case = similar_cases_data[0]["case"]
        answer = best_case.answer
        best_case.usage_count += 1
        db.add(best_case)
    else:
        answer = (
            "根据您的提问，我建议您："
            "1. 仔细对比不同版本的文本差异；"
            "2. 参考相关的校勘案例；"
            "3. 查看版本谱系图了解版本关系。"
            "如需更详细的指导，请提供更多上下文信息。"
        )

    suggestions = []
    if "校勘" in request.question or "对比" in request.question:
        suggestions.append("使用文本对比工具查看差异")
    if "版本" in request.question:
        suggestions.append("查看知识图谱了解版本关系")
    if "批注" in request.question:
        suggestions.append("在典籍共读空间中添加批注")

    ai_message = AIConversation(
        id=str(uuid4()),
        user_id=current_user.id,
        session_id=session_id,
        role="assistant",
        content=answer,
        metadata={
            "similar_cases": [
                {
                    "id": c["case"].id,
                    "title": c["case"].title,
                    "similarity": c["similarity"]
                }
                for c in similar_cases_data[:3]
            ],
            "suggestions": suggestions
        }
    )
    db.add(ai_message)
    await db.commit()

    return AIQueryResponse(
        answer=answer,
        session_id=session_id,
        similar_cases=[
            {
                "id": c["case"].id,
                "title": c["case"].title,
                "question": c["case"].question,
                "similarity": c["similarity"]
            }
            for c in similar_cases_data[:3]
        ],
        suggestions=suggestions
    )


@router.get(
    "/conversations/{session_id}",
    response_model=List[AIConversationResponse]
)
async def get_conversations(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取会话历史"""
    result = await db.execute(
        select(AIConversation)
        .where(AIConversation.session_id == session_id)
        .where(AIConversation.user_id == current_user.id)
        .order_by(AIConversation.created_at.asc())
    )
    conversations = result.scalars().all()

    return [AIConversationResponse.model_validate(c) for c in conversations]


@router.post("/tts", response_model=TTSResponse)
async def text_to_speech(
    request: TTSRequest,
    _current_user: User = Depends(get_current_user),
):
    """古韵听书 - TTS语音合成（简化实现）"""
    duration = len(request.text) / 5.0
    audio_url = f"/api/v1/tts/audio/{uuid4()}.mp3"

    return TTSResponse(
        audio_url=audio_url,
        duration=duration
    )


@router.post(
    "/cases",
    response_model=AICaseResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_case(
    case_data: AICaseCreate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_admin),
):
    """创建AI案例（管理员）"""
    new_case = AICase(**case_data.model_dump())
    db.add(new_case)
    await db.commit()
    await db.refresh(new_case)

    return AICaseResponse.model_validate(new_case)


@router.get("/cases", response_model=List[AICaseResponse])
async def list_cases(
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取AI案例列表"""
    query = select(AICase)

    if category:
        query = query.where(AICase.category == category)
    if keyword:
        query = query.where(
            AICase.question.contains(keyword) |
            AICase.keywords.contains(keyword)
        )

    query = query.order_by(desc(AICase.usage_count)).limit(limit)

    result = await db.execute(query)
    cases = result.scalars().all()

    return [AICaseResponse.model_validate(c) for c in cases]
