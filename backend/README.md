# 文献学教学智慧平台 v3.0 - 后端

基于 FastAPI + SQLAlchemy 的现代化 RESTful API 服务

## 快速开始

### 1. 安装依赖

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

### 3. 启动服务

```bash
# 开发模式（自动重载）
python app/main.py

# 或使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问:
- API 文档: http://localhost:8000/api/v1/docs
- 健康检查: http://localhost:8000/health

## 项目结构

```
backend/
├── app/
│   ├── api/                # API 路由
│   │   ├── deps.py         # 依赖注入
│   │   └── v1/
│   │       └── endpoints/  # 各模块端点
│   ├── core/               # 核心配置
│   │   ├── config.py       # 应用配置
│   │   └── security.py     # 认证安全
│   ├── db/                 # 数据库
│   │   ├── base.py         # Base 类
│   │   └── session.py      # 会话管理
│   ├── models/             # ORM 模型
│   ├── schemas/            # Pydantic Schemas
│   └── main.py             # 应用入口
├── scripts/                # 工具脚本
│   ├── init_db.py          # 初始化数据库
│   └── migrate_data.py     # 数据迁移
└── requirements.txt        # Python 依赖
```

## API 模块

- **认证 (auth)**: 用户登录、Token 管理
- **用户管理 (users)**: CRUD 操作、权限控制
- **文献管理 (documents)**: 文献的增删改查
- **文本管理 (texts)**: 文本内容的读取与搜索
- **校勘系统 (collations)**: 批注与校勘记录管理

## 配置说明

复制 `.env.example` 为 `.env` 并修改配置:

```env
SECRET_KEY="your-random-secret-key"
SQLITE_DB_PATH="../../data/scholar_v3.db"
```

⚠️ 生产环境请务必修改 SECRET_KEY!

## 开发建议

- 所有 API 使用异步函数 `async def`
- 数据库操作统一使用 `AsyncSession`
- 新增端点时记得在 `api/v1/__init__.py` 注册路由
- Pydantic Schemas 用于数据验证和响应序列化
