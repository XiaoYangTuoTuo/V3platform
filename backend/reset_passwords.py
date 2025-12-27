"""
重置迁移用户的密码
"""
import asyncio
from app.db.session import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_password_hash
from sqlalchemy import select

async def reset_user_passwords():
    """重置特定用户的密码"""
    async with AsyncSessionLocal() as session:
        # 要重置的用户列表
        password_resets = [
            ("admin", "admin123"),
            ("teacher", "teacher123"),
            ("student", "student123")
        ]
        
        for username, new_password in password_resets:
            result = await session.execute(
                select(User).where(User.username == username)
            )
            user = result.scalar_one_or_none()
            
            if user:
                user.password = get_password_hash(new_password)
                print(f"✓ 重置用户 '{username}' 的密码为: {new_password}")
            else:
                print(f"✗ 用户 '{username}' 不存在")
        
        await session.commit()
        print("\n密码重置完成!")

if __name__ == "__main__":
    asyncio.run(reset_user_passwords())
