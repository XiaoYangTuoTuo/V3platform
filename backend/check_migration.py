import asyncio
import sys
import os
sys.path.append(os.getcwd())

from app.db.session import AsyncSessionLocal
from app.models.user import User
from app.models.document import Document
from sqlalchemy import select

async def check_data():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User))
        users = result.scalars().all()
        print(f"Users found: {len(users)}")
        for u in users:
            print(f"- {u.username} ({u.role})")
            
        result = await session.execute(select(Document))
        docs = result.scalars().all()
        print(f"Documents found: {len(docs)}")

if __name__ == "__main__":
    asyncio.run(check_data())
