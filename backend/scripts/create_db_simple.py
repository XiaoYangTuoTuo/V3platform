#!/usr/bin/env python3
"""
简单的数据库创建脚本
使用SQLite内置模块创建数据库表和默认用户
"""
import os
import sqlite3

# 数据库路径
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "scholar_v3.db")

# 确保数据目录存在
os.makedirs(DB_DIR, exist_ok=True)

print(f"使用数据库路径: {DB_PATH}")

# 连接到数据库
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 创建用户表
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'student',
            avatar TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ 用户表创建成功")
except Exception as e:
    print(f"❌ 创建用户表失败: {e}")

# 创建文献表
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY,
            parent_id INTEGER,
            title TEXT NOT NULL,
            author TEXT,
            dynasty TEXT,
            version TEXT,
            description TEXT,
            cover_image TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (parent_id) REFERENCES documents(id)
        )
    ''')
    print("✅ 文献表创建成功")
except Exception as e:
    print(f"❌ 创建文献表失败: {e}")

# 创建文本表
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS texts (
            id INTEGER PRIMARY KEY,
            document_id INTEGER NOT NULL,
            chapter TEXT,
            sentence_index INTEGER,
            content TEXT NOT NULL,
            collation_notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (document_id) REFERENCES documents(id)
        )
    ''')
    print("✅ 文本表创建成功")
except Exception as e:
    print(f"❌ 创建文本表失败: {e}")

# 创建校勘记录表
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS collation_records (
            id TEXT PRIMARY KEY,
            text_id INTEGER NOT NULL,
            user_id TEXT NOT NULL,
            content TEXT NOT NULL,
            type TEXT,
            visibility TEXT DEFAULT 'public',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (text_id) REFERENCES texts(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    print("✅ 校勘记录表创建成功")
except Exception as e:
    print(f"❌ 创建校勘记录表失败: {e}")

# 创建积分记录表
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_points (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            action_type TEXT NOT NULL,
            points INTEGER NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    print("✅ 积分记录表创建成功")
except Exception as e:
    print(f"❌ 创建积分记录表失败: {e}")

# 添加默认用户
# 密码哈希值对应的明文密码是 'password123'
default_users = [
    ('admin-1', 'admin', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'admin'),
    ('teacher-1', 'teacher', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'teacher'),
    ('student-1', 'student', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'student')
]

try:
    # 先清空用户表（如果需要）
    # cursor.execute("DELETE FROM users")
    
    # 添加默认用户
    cursor.executemany(
        "INSERT OR IGNORE INTO users (id, username, password, role) VALUES (?, ?, ?, ?)",
        default_users
    )
    
    # 提交事务
    conn.commit()
    
    # 检查添加结果
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    print(f"✅ 成功添加 {user_count} 个用户")
    
    # 显示用户信息
    print("\n默认账号信息:")
    print("  - admin / password123 (角色: admin)")
    print("  - teacher / password123 (角色: teacher)")
    print("  - student / password123 (角色: student)")
    
except Exception as e:
    print(f"❌ 添加默认用户失败: {e}")
    conn.rollback()

# 关闭连接
conn.close()
print("\n✅ 数据库初始化完成!")
