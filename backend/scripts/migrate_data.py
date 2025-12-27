"""
数据迁移脚本: 从 v2 (data/scholar.db) 迁移到 v3 架构
"""
import asyncio
import sqlite3
import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from app.db.session import AsyncSessionLocal
from app.models import User, Document, Text, CollationRecord, UserPoint
from app.core.security import get_password_hash


async def migrate_users(old_db_path: str):
    """迁移用户数据"""
    print("\n📊 开始迁移用户数据...")
    
    conn = sqlite3.connect(old_db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    
    async with AsyncSessionLocal() as db:
        migrated = 0
        for user in users:
            # 检查用户是否已存在
            result = await db.execute(select(User).where(User.id == user['id']))
            if result.scalar_one_or_none():
                print(f"  ⚠️  用户 {user['username']} 已存在,跳过")
                continue
            
            # 迁移用户（密码需要重新哈希）
            new_user = User(
                id=user['id'],
                username=user['username'],
                password=get_password_hash(user['password']),  # 哈希原始密码
                role=user['role'] or 'student',
                avatar=user['avatar'],
                created_at=user['created_at']
            )
            db.add(new_user)
            migrated += 1
        
        await db.commit()
        print(f"✅ 用户迁移完成: {migrated} 条记录")
    
    conn.close()


async def migrate_documents(old_db_path: str):
    """迁移文献数据"""
    print("\n📚 开始迁移文献数据...")
    
    conn = sqlite3.connect(old_db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM documents ORDER BY id")
    documents = cursor.fetchall()
    
    async with AsyncSessionLocal() as db:
        migrated = 0
        for doc in documents:
            # 检查是否已存在
            result = await db.execute(select(Document).where(Document.id == doc['id']))
            if result.scalar_one_or_none():
                print(f"  ⚠️  文献 {doc['title']} 已存在,跳过")
                continue
            
            # 保留原始 ID
            new_doc = Document(
                id=doc['id'],
                parent_id=doc['parent_id'],
                title=doc['title'],
                author=doc['author'],
                dynasty=doc['dynasty'],
                version=doc['version'],
                description=doc['description'],
                cover_image=doc['cover_image'],
                created_at=doc['created_at']
            )
            db.add(new_doc)
            migrated += 1
        
        await db.commit()
        print(f"✅ 文献迁移完成: {migrated} 条记录")
    
    conn.close()


async def migrate_texts(old_db_path: str):
    """迁移文本数据"""
    print("\n📄 开始迁移文本数据...")
    
    conn = sqlite3.connect(old_db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as count FROM texts")
    total = cursor.fetchone()['count']
    print(f"  总计 {total} 条文本记录")
    
    cursor.execute("SELECT * FROM texts ORDER BY id")
    
    async with AsyncSessionLocal() as db:
        migrated = 0
        batch_size = 100
        batch = []
        
        for text in cursor:
            # 检查文献是否存在
            result = await db.execute(select(Document).where(Document.id == text['document_id']))
            if not result.scalar_one_or_none():
                print(f"  ⚠️  文本 {text['id']} 对应的文献不存在,跳过")
                continue
            
            # 检查文本是否已存在
            result = await db.execute(select(Text).where(Text.id == text['id']))
            if result.scalar_one_or_none():
                continue
            
            new_text = Text(
                id=text['id'],
                document_id=text['document_id'],
                chapter=text['chapter'],
                sentence_index=text['sentence_index'],
                content=text['content'],
                collation_notes=text['collation_notes']
            )
            batch.append(new_text)
            
            # 批量提交
            if len(batch) >= batch_size:
                db.add_all(batch)
                await db.commit()
                migrated += len(batch)
                print(f"  进度: {migrated}/{total}")
                batch = []
        
        # 提交剩余数据
        if batch:
            db.add_all(batch)
            await db.commit()
            migrated += len(batch)
        
        print(f"✅ 文本迁移完成: {migrated} 条记录")
    
    conn.close()


async def migrate_collations(old_db_path: str):
    """迁移校勘记录"""
    print("\n✍️  开始迁移校勘记录...")
    
    conn = sqlite3.connect(old_db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 检查表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='collation_records'")
    if not cursor.fetchone():
        print("  ⚠️  源数据库中不存在 collation_records 表,跳过")
        conn.close()
        return
    
    cursor.execute("SELECT * FROM collation_records")
    records = cursor.fetchall()
    
    async with AsyncSessionLocal() as db:
        migrated = 0
        for record in records:
            # 检查是否已存在
            result = await db.execute(select(CollationRecord).where(CollationRecord.id == record['id']))
            if result.scalar_one_or_none():
                continue
            
            new_record = CollationRecord(
                id=record['id'],
                text_id=record['text_id'],
                user_id=record['user_id'],
                content=record['content'],
                type=record['type'] or 'note',
                visibility=record['visibility'] or 'public',
                created_at=record['created_at']
            )
            db.add(new_record)
            migrated += 1
        
        await db.commit()
        print(f"✅ 校勘记录迁移完成: {migrated} 条记录")
    
    conn.close()


async def migrate_points(old_db_path: str):
    """迁移积分记录"""
    print("\n⭐ 开始迁移积分记录...")
    
    conn = sqlite3.connect(old_db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 检查表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='user_points'")
    if not cursor.fetchone():
        print("  ⚠️  源数据库中不存在 user_points 表,跳过")
        conn.close()
        return
    
    cursor.execute("SELECT * FROM user_points")
    points = cursor.fetchall()
    
    async with AsyncSessionLocal() as db:
        migrated = 0
        for point in points:
            # 检查是否已存在
            result = await db.execute(select(UserPoint).where(UserPoint.id == point['id']))
            if result.scalar_one_or_none():
                continue
            
            new_point = UserPoint(
                id=point['id'],
                user_id=point['user_id'],
                action_type=point['action_type'],
                points=point['points'],
                timestamp=point['timestamp']
            )
            db.add(new_point)
            migrated += 1
        
        await db.commit()
        print(f"✅ 积分记录迁移完成: {migrated} 条记录")
    
    conn.close()


async def main():
    """主迁移流程"""
    print("=" * 60)
    print("🚀 数据迁移工具 v2 → v3")
    print("=" * 60)
    
    # 源数据库路径
    old_db_path = Path(__file__).parent.parent.parent.parent / "data" / "scholar.db"
    
    if not old_db_path.exists():
        print(f"❌ 错误: 源数据库不存在: {old_db_path}")
        return
    
    print(f"\n📁 源数据库: {old_db_path}")
    print(f"📁 目标数据库: data/scholar_v3.db")
    
    input("\n按回车键开始迁移...")
    
    try:
        # 按顺序迁移数据
        await migrate_users(str(old_db_path))
        await migrate_documents(str(old_db_path))
        await migrate_texts(str(old_db_path))
        await migrate_collations(str(old_db_path))
        await migrate_points(str(old_db_path))
        
        print("\n" + "=" * 60)
        print("🎉 数据迁移完成!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 迁移失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
