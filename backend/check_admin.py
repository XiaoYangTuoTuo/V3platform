import asyncio
from app.db.session import AsyncSessionLocal
from app.models.user import User
from app.core.security import verify_password
from sqlalchemy import select

async def check_admin():
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.username == 'admin')
        )
        admin_user = result.scalar_one_or_none()
        
        if admin_user:
            print(f"✓ User 'admin' found")
            print(f"  ID: {admin_user.id}")
            print(f"  Role: {admin_user.role}")
            print(f"  Password hash (first 30 chars): {admin_user.password[:30] if admin_user.password else 'None'}")
            
            # Test password verification
            test_passwords = ['admin123', '123456', 'admin']
            for pwd in test_passwords:
                result = verify_password(pwd, admin_user.password)
                print(f"  Password '{pwd}' matches: {result}")
        else:
            print("✗ User 'admin' not found in database")

if __name__ == "__main__":
    asyncio.run(check_admin())
