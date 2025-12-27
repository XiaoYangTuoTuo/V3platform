# 文献学教学智慧平台 v3.0

## 项目简介

基于前后端分离架构的现代化文献学教学管理系统,采用 **React + TypeScript + FastAPI** 技术栈,提供高性能、高并发的教学资源管理能力。

## 架构概览

```
v3_platform/
├── backend/          # FastAPI 后端服务
│   ├── app/          # 应用代码
│   │   ├── api/      # API 端点
│   │   ├── models/   # 数据库模型
│   │   ├── schemas/  # Pydantic Schemas
│   │   ├── core/     # 核心配置
│   │   └── db/       # 数据库连接
│   ├── scripts/      # 工具脚本
│   └── requirements.txt
│
└── frontend/         # React 前端应用
    ├── src/
    │   ├── pages/    # 页面组件
    │   ├── components/ # 通用组件
    │   ├── services/   # API 服务
    │   └── contexts/   # 状态管理
    └── package.json
```

## 技术栈

### 后端
- **框架**: Python FastAPI
- **数据库**: SQLite (开发) / PostgreSQL (生产可选)
- **ORM**: SQLAlchemy 2.0 (异步)
- **认证**: JWT Token
- **数据验证**: Pydantic V2

### 前端
- **框架**: React 18 + TypeScript
- **构建工具**: Vite 5
- **UI 组件**: shadcn/ui + Tailwind CSS
- **路由**: React Router v6
- **HTTP 客户端**: Axios
- **图标**: Lucide React

## 快速开始

### 1. 安装后端依赖

```bash
cd v3_platform/backend
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
# 创建表结构
python scripts/init_db.py

# 从 v2 迁移数据（可选）
python scripts/migrate_data.py
```

### 3. 启动后端服务

```bash
python app/main.py
# 或
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端服务运行在: http://localhost:8000
API 文档: http://localhost:8000/api/v1/docs

### 4. 安装前端依赖

```bash
cd v3_platform/frontend
npm install
```

### 5. 启动前端开发服务器

```bash
npm run dev
```

前端应用运行在: http://localhost:5173

## 核心功能

### 认证系统
- JWT Token 认证
- 基于角色的权限控制 (管理员/教师/学生)
- Token 自动刷新机制

### 文献管理
- 文献的增删改查
- 版本继承关系管理
- 全文搜索与筛选
- 文本内容阅读

### 校勘系统
- 批注与校勘记录
- 公开/私有可见性控制
- 用户积分系统

### 用户管理
- 用户信息管理
- 角色权限分配
- 积分统计

## API 端点

### 认证 (/api/v1/auth)
- `POST /login` - 用户登录
- `POST /logout` - 用户登出

### 用户管理 (/api/v1/users)
- `GET /` - 获取用户列表
- `POST /` - 创建用户 (管理员)
- `GET /me` - 获取当前用户信息
- `GET /{user_id}` - 获取指定用户
- `PUT /{user_id}` - 更新用户
- `DELETE /{user_id}` - 删除用户 (管理员)
- `GET /{user_id}/points` - 获取用户积分

### 文献管理 (/api/v1/documents)
- `GET /` - 获取文献列表 (支持搜索、分页)
- `POST /` - 创建文献 (管理员)
- `GET /{document_id}` - 获取文献详情
- `PUT /{document_id}` - 更新文献 (管理员)
- `DELETE /{document_id}` - 删除文献 (管理员)
- `GET /{document_id}/versions` - 获取版本列表

### 文本管理 (/api/v1/texts)
- `GET /` - 获取文本列表
- `POST /` - 创建文本 (管理员)
- `GET /{text_id}` - 获取指定文本
- `GET /search/` - 全文搜索
- `DELETE /{text_id}` - 删除文本 (管理员)

### 校勘系统 (/api/v1/collations)
- `POST /` - 创建校勘记录
- `GET /` - 获取文本的校勘记录
- `GET /my` - 获取当前用户的校勘记录
- `DELETE /{record_id}` - 删除校勘记录

## 数据库模型

### 用户 (users)
```sql
id (VARCHAR): 用户UUID
username (VARCHAR): 用户名
password (VARCHAR): 密码哈希
role (VARCHAR): 角色 (admin/teacher/student)
avatar (VARCHAR): 头像URL
created_at (DATETIME): 创建时间
```

### 文献 (documents)
```sql
id (INT): 文献ID
parent_id (INT): 父文献ID
title (VARCHAR): 书名
author (VARCHAR): 作者
dynasty (VARCHAR): 朝代
version (VARCHAR): 版本
description (TEXT): 描述
cover_image (VARCHAR): 封面图
created_at (DATETIME): 创建时间
```

### 文本 (texts)
```sql
id (INT): 文本ID
document_id (INT): 所属文献
chapter (VARCHAR): 章节
sentence_index (INT): 句序号
content (TEXT): 正文
collation_notes (TEXT): 校勘记
```

### 校勘记录 (collation_records)
```sql
id (VARCHAR): 记录UUID
text_id (INT): 关联文本
user_id (VARCHAR): 创建用户
content (TEXT): 批注内容
type (VARCHAR): 类型
visibility (VARCHAR): 可见性
created_at (DATETIME): 创建时间
```

### 积分记录 (user_points)
```sql
id (VARCHAR): 记录UUID
user_id (VARCHAR): 用户ID
action_type (VARCHAR): 行为类型
points (INT): 积分值
timestamp (DATETIME): 时间戳
```

## 开发建议

### 后端开发
- 使用异步函数 `async def` 编写所有端点
- 数据库操作统一使用 `AsyncSession`
- Pydantic Schemas 负责数据验证
- 新增端点需在 `api/v1/__init__.py` 注册

### 前端开发
- 遵循 Tailwind CSS 工具类优先原则
- 使用 shadcn/ui 组件: `npx shadcn@latest add [component]`
- API 调用统一使用 `apiClient` 实例
- 路由权限控制通过 `PrivateRoute` 组件

## 部署

### 后端部署 (生产环境)
1. 切换到 PostgreSQL 数据库
2. 设置环境变量 `SECRET_KEY`
3. 使用 Gunicorn + Uvicorn Workers
```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### 前端部署
```bash
cd frontend
npm run build
# 将 dist/ 目录部署到静态服务器
```

## 许可证

Copyright © 2025 文献学教学智慧平台. All rights reserved.

## 版本历史

- **v3.0.0** (2025-12-25): 前后端分离架构重构,FastAPI + React 实现
- **v2.x**: 基于 Streamlit 的单体应用
