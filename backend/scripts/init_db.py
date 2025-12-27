"""
数据库初始化脚本
创建所有表结构
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db.session import engine
from app.db.base import Base
from app.models import (
    User, Document, Text, CollationRecord, UserPoint,
    Version, VersionRelation,
    Annotation, Note, Discussion,
    AIConversation, AICase,
    LearningRecord, TeacherIntervention,
    Badge, UserBadge, PointsRule, PointsShop,
    Course, Student, Assignment
)


async def init_db():
    """创建所有表"""
    print("开始创建数据库表...")
    
    async with engine.begin() as conn:
        # 删除所有表（慎用！）
        # await conn.run_sync(Base.metadata.drop_all)
        
        # 创建所有表
        await conn.run_sync(Base.metadata.create_all)
    
    print("✅ 数据库表创建完成!")
    print("\n已创建的表:")
    print("  核心表:")
    print("    - users (用户)")
    print("    - documents (文献)")
    print("    - texts (文本)")
    print("    - collation_records (校勘记录)")
    print("    - user_points (积分记录)")
    print("  版本管理:")
    print("    - versions (版本)")
    print("    - version_relations (版本关系)")
    print("  典籍共读:")
    print("    - annotations (批注)")
    print("    - notes (笔记)")
    print("    - discussions (讨论)")
    print("  AI学伴:")
    print("    - ai_conversations (AI对话)")
    print("    - ai_cases (AI案例)")
    print("  学情分析:")
    print("    - learning_records (学习记录)")
    print("    - teacher_interventions (教学干预)")
    print("  徽章系统:")
    print("    - badges (徽章)")
    print("    - user_badges (用户徽章)")
    print("    - points_rules (积分规则)")
    print("    - points_shop (积分商城)")
    print("  教学管理:")
    print("    - courses (课程)")
    print("    - students (学生)")
    print("    - assignments (作业)")


if __name__ == "__main__":
    asyncio.run(init_db())
