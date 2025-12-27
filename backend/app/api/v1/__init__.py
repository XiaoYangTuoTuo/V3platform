from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth, users, documents, texts, collations,
    students, courses, assignments, versions,
    ai, ai_assistant, analytics, co_reading, badges
)

api_router = APIRouter()

# 注册各模块路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])
api_router.include_router(students.router, prefix="/students", tags=["学生管理"])
api_router.include_router(courses.router, prefix="/courses", tags=["课程管理"])
api_router.include_router(
    assignments.router,
    prefix="/assignments",
    tags=["作业管理"]
)
api_router.include_router(
    documents.router,
    prefix="/documents",
    tags=["文献管理"]
)
api_router.include_router(
    texts.router, 
    prefix="/texts", 
    tags=["文本管理"]
)
api_router.include_router(
    collations.router,
    prefix="/collations",
    tags=["校勘系统"]
)
api_router.include_router(
    versions.router,
    prefix="/versions",
    tags=["版本管理-知识图谱"]
)
api_router.include_router(ai.router, tags=["AI对话"])
api_router.include_router(
    ai_assistant.router, 
    prefix="/ai", 
    tags=["AI智慧学伴"]
)
api_router.include_router(
    analytics.router,
    prefix="/analytics",
    tags=["学情分析"]
)
api_router.include_router(
    co_reading.router,
    prefix="/co-reading",
    tags=["典籍共读空间"]
)
api_router.include_router(
    badges.router,
    prefix="/badges",
    tags=["徽章系统"]
)
