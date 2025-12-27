import asyncio
import sqlite3
import sys
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

sys.path.append(os.getcwd())

from app.db.session import AsyncSessionLocal, engine
from app.db.base import Base
# Make sure all models are imported so Base knows them
from app.models import User, Student, Course, Assignment, Document, CollationRecord, Text, UserPoint
from app.core.security import get_password_hash

LEGACY_DB_PATH = r"C:\Alpaca\pro\新建文件夹\data\scholar.db"

async def create_tables():
    print("Creating tables if not exist...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def migrate_users(session: AsyncSession, legacy_conn):
    print("\n--- Migrating Users ---")
    cursor = legacy_conn.cursor()
    cursor.execute("SELECT id, username, password, role, avatar FROM users") 
    users = cursor.fetchall()
    
    count = 0
    skipped = 0
    failed = 0
    
    for row in users:
        legacy_id, username, password, role, avatar = row
        
        try:
            # Check exist
            existing = await session.get(User, legacy_id)
            if existing:
                skipped += 1
                continue

            # Password handling
            final_password = None
            if not password:
                 final_password = get_password_hash("123456")
            elif password.startswith("$2b$") or password.startswith("$2a$"):
                 final_password = password
            else:
                 # Truncate and hash
                 safe_pwd = password[:50]
                 final_password = get_password_hash(safe_pwd)
            
            new_user = User(
                id=legacy_id,
                username=username,
                password=final_password,
                role=role,
                avatar=avatar
            )
            session.add(new_user)
            count += 1
        except Exception as e:
            print(f"[ERROR] User {username} failed: {e}")
            failed += 1
    
    # Flush to check for constraints
    try:
        await session.flush()
        print(f"Users: {count} prepared, {skipped} skipped, {failed} failed.")
    except Exception as e:
        print(f"Users flush failed: {e}")

async def migrate_documents(session: AsyncSession, legacy_conn):
    print("\n--- Migrating Documents ---")
    cursor = legacy_conn.cursor()
    
    # Check columns
    cursor.execute("PRAGMA table_info(documents)")
    columns = [col[1] for col in cursor.fetchall()]
    print(f"Legacy Document Columns: {columns}")
    
    query_cols = ["id", "title"]
    # Check for content or similar
    if "content" in columns:
        query_cols.append("content")
    if "author" in columns:
        query_cols.append("author")
    
    try:
        cursor.execute(f"SELECT {', '.join(query_cols)} FROM documents")
        docs = cursor.fetchall()
    except Exception as e:
        print(f"Failed to query documents: {e}")
        return

    count = 0
    for row in docs:
        # Map row to dict
        data = dict(zip(query_cols, row))
        
        try:
             # If mapping id is complex, or conflict, we might need logic.
             # Assuming id is int.
             doc_id = int(data.get("id"))
             
             # Check exist
             existing = await session.get(Document, doc_id)
             if existing:
                 continue

             new_doc = Document(
                 id=doc_id,
                 title=data.get("title"),
                 author=data.get("author", "Unknown"),
                 # Map legacy 'path' -> 'description' if content missing
                 description=data.get("path", "") or data.get("content", ""),
                 # content field doesn't exist in V3 Document model?
                 # Checked models/document.py: id, title, author, description, cover_image.
                 # NO content field. Text model has content.
                 # So we map path/content to description or skip.
             )
             session.add(new_doc)
             count += 1
        except Exception as e:
            print(f"Doc {data.get('id')} failed: {e}")

    try:
        await session.flush()
        print(f"Documents: {count} prepared.")
    except Exception as e:
        print(f"Documents flush failed: {e}")

from app.core.config import settings

async def main():
    if not os.path.exists(LEGACY_DB_PATH):
        print(f"Legacy DB not found: {LEGACY_DB_PATH}")
        return
    
    print(f"DEBUG: SQLALCHEMY_DATABASE_URI = {settings.SQLALCHEMY_DATABASE_URI}")
    # Resolve relative path manually to see
    db_relative = settings.SQLITE_DB_PATH
    db_abs = os.path.abspath(os.path.join(os.getcwd(), "app/core", db_relative)) # Assuming config location logic
    print(f"DEBUG: Resolved DB Path (Calculated): {db_abs}")

    legacy_conn = sqlite3.connect(LEGACY_DB_PATH)
    
    await create_tables()
    
    async with AsyncSessionLocal() as session:
        await migrate_users(session, legacy_conn)
        await migrate_documents(session, legacy_conn)
        
        try:
            await session.commit()
            print("\nMigration SUCCESS: Changes committed.")
        except Exception as e:
            print(f"\nMigration FAILED during commit: {e}")
            await session.rollback()
        
    legacy_conn.close()

if __name__ == "__main__":
    asyncio.run(main())
