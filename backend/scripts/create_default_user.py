#!/usr/bin/env python3
"""
创建默认用户脚本
使用同步方式创建数据库表并添加默认用户
"""
import os
import sys
import sqlite3
from sqlalchemy import create_engine, Column, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# 导入密码哈希函数
from app.core.security import get_password_hash

# 数据库配置
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "scholar_v3.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

# 创建同步引擎
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建Base类
Base = declarative_base()

# 定义用户模型
class User(Base):
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    role = Column(String(20), default="student")
    avatar = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)

# 创建所有表
def create_tables():
    """创建所有表"""
    print(f"创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("✅ 数据库表创建完成!")

# 添加默认用户
def add_default_users():
    """添加默认用户"""
    db = SessionLocal()
    
    try:
        # 检查是否已有用户
        existing_users = db.query(User).count()
        if existing_users > 0:
            print(f"⚠️  数据库中已有 {existing_users} 个用户，跳过添加默认用户")
            return
        
        # 默认用户列表
        default_users = [
            {"id": "admin-1", "username": "admin", "password": "123", "role": "admin", "avatar": ""},
            {"id": "teacher-1", "username": "teacher", "password": "123", "role": "teacher", "avatar": ""},
            {"id": "student-1", "username": "student", "password": "123", "role": "student", "avatar": ""}
        ]
        
        print("添加默认用户...")
        for user_data in default_users:
            # 创建用户实例
            user = User(
                id=user_data["id"],
                username=user_data["username"],
                password=get_password_hash(user_data["password"]),
                role=user_data["role"],
                avatar=user_data["avatar"]
            )
            db.add(user)
        
        # 提交事务
        db.commit()
        print("✅ 默认用户添加完成!")
        print("\n默认账号信息:")
        for user_data in default_users:
            print(f"  - {user_data['username']} / {user_data['password']} (角色: {user_data['role']})")
            
    except Exception as e:
        print(f"❌ 添加默认用户失败: {e}")
        db.rollback()
    finally:
        db.close()

# 主函数
def main():
    print(f"数据库路径: {DB_PATH}")
    
    # 创建表
    create_tables()
    
    # 添加默认用户
    add_default_users()

if __name__ == "__main__":
    main()
