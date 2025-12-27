"""
创建测试用户脚本
"""
import asyncio
import sys
import os

sys.path.append(os.getcwd())

from app.db.session import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_password_hash
from sqlalchemy import select

async def create_test_users():
    """创建测试用户"""
    async with AsyncSessionLocal() as session:
        # 测试用户列表
        test_users = [
            {
                "username": "admin",
                "password": "admin123",
                "role": "admin",
                "avatar": None
            },
            {
                "username": "teacher",
                "password": "teacher123",
                "role": "teacher",
                "avatar": None
            },
            {
                "username": "student",
                "password": "student123",
                "role": "student",
                "avatar": None
            }
        ]
        
        created_count = 0
        existing_count = 0
        
        for user_data in test_users:
            # 检查用户是否已存在
            result = await session.execute(
                select(User).where(User.username == user_data["username"])
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print(f"✓ 用户 '{user_data['username']}' 已存在")
                existing_count += 1
            else:
                # 创建新用户
                new_user = User(
                    username=user_data["username"],
                    password=get_password_hash(user_data["password"]),
                    role=user_data["role"],
                    avatar=user_data["avatar"]
                )
                session.add(new_user)
                print(f"✓ 创建用户 '{user_data['username']}' (密码: {user_data['password']})")
                created_count += 1
        
        await session.commit()
        
        print(f"\n总结: 创建 {created_count} 个新用户, {existing_count} 个用户已存在")
        
        # 显示所有测试用户信息
        print("\n=== 测试账号信息 ===")
        for user_data in test_users:
            print(f"用户名: {user_data['username']:10} | 密码: {user_data['password']:12} | 角色: {user_data['role']}")

if __name__ == "__main__":
    asyncio.run(create_test_users())
