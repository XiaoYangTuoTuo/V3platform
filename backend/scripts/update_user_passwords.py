#!/usr/bin/env python3
"""
更新用户密码哈希脚本
将数据库中现有的bcrypt哈希替换为sha256_crypt哈希
"""
import os
import sqlite3

# 数据库路径
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "scholar_v3.db")

# 确保数据目录存在
os.makedirs(DB_DIR, exist_ok=True)

print(f"使用数据库路径: {DB_PATH}")

# 添加项目根目录到Python路径
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# 导入密码哈希函数
from app.core.security import get_password_hash

# 连接到数据库
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 更新用户密码哈希
def update_user_passwords():
    """更新所有用户的密码哈希为sha256_crypt"""
    try:
        # 获取所有用户
        cursor.execute("SELECT id, username FROM users")
        users = cursor.fetchall()
        
        if not users:
            print("❌ 没有找到用户")
            return
        
        print(f"找到 {len(users)} 个用户，准备更新密码哈希...")
        
        # 默认密码
        default_password = "password123"
        
        # 更新每个用户的密码
        for user_id, username in users:
            # 生成新的sha256_crypt哈希
            hashed_password = get_password_hash(default_password)
            
            # 更新数据库
            cursor.execute(
                "UPDATE users SET password = ? WHERE id = ?",
                (hashed_password, user_id)
            )
            
            print(f"✅ 更新用户 {username} 的密码哈希成功")
        
        # 提交事务
        conn.commit()
        print(f"\n✅ 成功更新 {len(users)} 个用户的密码哈希")
        print(f"\n所有用户的默认密码为: {default_password}")
        
    except Exception as e:
        print(f"❌ 更新用户密码哈希失败: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    update_user_passwords()
