-- 创建用户表
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT DEFAULT 'student',
    avatar TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 创建文献表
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
);

-- 创建文本表
CREATE TABLE IF NOT EXISTS texts (
    id INTEGER PRIMARY KEY,
    document_id INTEGER NOT NULL,
    chapter TEXT,
    sentence_index INTEGER,
    content TEXT NOT NULL,
    collation_notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (document_id) REFERENCES documents(id)
);

-- 创建校勘记录表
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
);

-- 创建积分记录表
CREATE TABLE IF NOT EXISTS user_points (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    action_type TEXT NOT NULL,
    points INTEGER NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 添加默认用户
-- 密码使用简单的哈希值，实际生产环境应该使用安全的哈希算法
INSERT OR IGNORE INTO users (id, username, password, role) VALUES
('admin-1', 'admin', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'admin'),
('teacher-1', 'teacher', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'teacher'),
('student-1', 'student', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'student');

-- 以上密码哈希对应的明文密码都是 'password123'
