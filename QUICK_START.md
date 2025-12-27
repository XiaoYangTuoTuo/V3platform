# V3平台快速启动指南

## 环境要求

- Python 3.9+
- Node.js 18+
- npm 或 yarn

## 后端启动

```bash
# 1. 进入后端目录
cd v3_platform/backend

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据库（首次运行）
python scripts/init_db.py

# 4. 启动后端服务
python app/main.py
# 或
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端服务运行在: http://localhost:8000
API文档: http://localhost:8000/api/v1/docs

## 前端启动

```bash
# 1. 进入前端目录
cd v3_platform/frontend

# 2. 安装依赖
npm install

# 3. 配置环境变量（如需要）
cp .env.example .env
# 编辑 .env 文件，设置 API_BASE_URL=http://localhost:8000/api/v1

# 4. 启动开发服务器
npm run dev
```

前端应用运行在: http://localhost:5173

## 功能模块说明

### 1. 校勘实践 (`/collations`)
- 文本对比工具：输入两个文本ID进行对比
- 差异高亮：红色显示删除，绿色显示新增
- 校勘记编辑：保存对比结果

### 2. 知识图谱工坊 (`/knowledge-graph`)
- 版本谱系图：交互式网络图展示版本关系
- 节点详情：点击节点查看版本信息
- 多维筛选：按时代、地域、版本类型筛选

### 3. AI智慧学伴 (`/ai-assistant`)
- 智能问答：基于TF-IDF检索相似案例
- 操作提示：提供步骤化引导
- 古韵听书：TTS语音合成

### 4. 典籍共读空间 (`/co-reading`)
- 协作批注：多人同时标注，颜色区分
- 笔记管理：公开/私密笔记
- 讨论交流：针对文本段落讨论

### 5. 墨香积分系统 (`/points`)
- 积分查看：总积分、可用积分
- 徽章墙：展示已获得徽章
- 积分商城：使用积分兑换商品

### 6. 学情分析面板 (`/analytics`)
- 数据统计：完成率、错误率等指标
- 教学干预：教师推送资源和指导
- 积分排行榜：学生排名

## API端点概览

### 校勘系统
- `POST /api/v1/collations/compare` - 文本对比
- `POST /api/v1/collations/` - 创建校勘记

### 版本管理
- `GET /api/v1/versions/graph/{document_id}` - 获取版本图谱
- `GET /api/v1/versions/` - 获取版本列表

### AI学伴
- `POST /api/v1/ai/query` - AI问答
- `GET /api/v1/ai/conversations/{session_id}` - 会话历史

### 典籍共读
- `POST /api/v1/co-reading/annotations` - 创建批注
- `POST /api/v1/co-reading/notes` - 创建笔记
- `POST /api/v1/co-reading/discussions` - 创建讨论

### 学情分析
- `GET /api/v1/analytics/summary` - 学情摘要
- `POST /api/v1/analytics/interventions` - 创建干预

### 徽章系统
- `GET /api/v1/badges/points/summary` - 积分摘要
- `GET /api/v1/badges/shop` - 积分商城

## 测试数据

创建测试数据的示例：

```python
# 在Python shell中运行
from app.db.session import SessionLocal
from app.models import Document, Text, Version

db = SessionLocal()

# 创建文献
doc = Document(title="论语", author="孔子", dynasty="春秋")
db.add(doc)
db.commit()

# 创建文本
text1 = Text(document_id=doc.id, content="学而时习之，不亦说乎？")
text2 = Text(document_id=doc.id, content="学而时习之，不亦悦乎？")
db.add_all([text1, text2])
db.commit()

# 创建版本
version = Version(document_id=doc.id, version_name="明刻本", era="明")
db.add(version)
db.commit()
```

## 常见问题

### 1. 数据库初始化失败
确保SQLite数据库文件路径正确，检查 `app/core/config.py` 中的数据库配置。

### 2. CORS错误
检查 `app/main.py` 中的CORS配置，确保前端地址在允许列表中。

### 3. 前端API调用失败
检查 `.env` 文件中的 `API_BASE_URL` 配置是否正确。

### 4. JWT Token过期
在 `AuthContext.tsx` 中实现Token刷新机制。

## 下一步

1. 完善前端页面实现
2. 添加单元测试
3. 优化响应式设计
4. 应用UI设计规范
5. 性能优化和部署配置

更多详细信息请参考 `FEATURE_UPGRADE_SUMMARY.md`。


