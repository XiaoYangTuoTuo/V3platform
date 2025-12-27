# 文献学教学智慧平台 v3.0 - 前端

基于 React 18 + TypeScript + Vite + shadcn/ui 的现代化前端应用

## 快速开始

### 1. 安装依赖

```bash
cd v3_platform/frontend
npm install
```

### 2. 配置环境

```bash
cp .env.example .env
# 编辑 .env 文件,设置后端 API 地址
```

### 3. 启动开发服务器

```bash
npm run dev
```

访问: http://localhost:5173

## 项目结构

```
frontend/
├── src/
│   ├── components/        # 通用组件
│   │   └── Layout.tsx     # 布局组件
│   ├── contexts/          # Context 状态管理
│   │   └── AuthContext.tsx
│   ├── pages/             # 页面组件
│   │   ├── Login.tsx
│   │   └── Dashboard.tsx
│   ├── services/          # API 服务
│   │   └── api.ts
│   ├── types/             # TypeScript 类型
│   │   └── index.ts
│   ├── lib/               # 工具函数
│   │   └── utils.ts
│   ├── App.tsx            # 主应用
│   ├── main.tsx           # 入口文件
│   └── index.css          # 全局样式
├── public/                # 静态资源
├── components.json        # shadcn/ui 配置
├── tailwind.config.js     # Tailwind CSS 配置
└── vite.config.ts         # Vite 配置
```

## 技术栈

- **React 18**: 前端框架
- **TypeScript**: 类型安全
- **Vite**: 构建工具
- **Tailwind CSS**: 样式框架
- **shadcn/ui**: 组件库
- **React Router**: 路由管理
- **Axios**: HTTP 客户端
- **Lucide React**: 图标库

## 功能特性

- ✅ JWT Token 认证
- ✅ 响应式布局
- ✅ 深色模式支持
- ✅ 现代化 UI 设计
- ✅ 路由权限控制
- ✅ API 自动拦截

## 开发建议

- 使用 shadcn/ui 添加新组件: `npx shadcn@latest add button`
- 遵循 Tailwind CSS 工具类优先原则
- 使用 Context API 管理全局状态
- API 调用统一使用 `apiClient` 实例

## 构建生产版本

```bash
npm run build
npm run preview  # 预览生产构建
```
