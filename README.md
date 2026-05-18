# PhotoStudio v2

摄影工作室管理系统 - 基于 FastAPI + Vue 3 构建

## 技术栈

- **后端**: FastAPI + SQLAlchemy + MySQL
- **前端**: Vue 3 + Vite + Pinia + Vue Router
- **数据库**: MySQL 8.0+

## 环境要求

- Python 3.11+
- Node.js 18+
- MySQL 8.0+

## 快速开始

### 1. 安装依赖

```powershell
# 安装后端依赖
cd k:\Trae_workk\st_sqlshixunwork\photostudio_v2\backend
pip install -r requirements.txt

# 安装前端依赖
cd k:\Trae_workk\st_sqlshixunwork\photostudio_v2\frontend
npm install
```

### 2. 数据库配置

确保 MySQL 中已创建数据库 `YGGL`：

```sql
CREATE DATABASE YGGL;
```

数据库连接配置（`backend/app/config.py`）：

- 服务器: `localhost`
- 数据库: `YGGL`
- 用户: `root`
- 密码: `122616`

### 3. 启动服务

```powershell
# 启动后端服务
cd k:\Trae_workk\st_sqlshixunwork\photostudio_v2\backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8888 --reload

# 启动前端服务（新开终端）
cd k:\Trae_workk\st_sqlshixunwork\photostudio_v2\frontend
npm run dev
```

## 访问地址

| 服务    | 地址                                 |
| ----- | ---------------------------------- |
| 前端页面  | <http://localhost:5173>            |
| 后端API | <http://localhost:8888>            |
| API文档 | <http://localhost:8888/docs>       |
| 健康检查  | <http://localhost:8888/api/health> |

## 默认账号

| 用户名          | 密码          | 角色        |
| ------------ | ----------- | --------- |
| admin        | admin123    | 管理员（全部权限） |
| owner        | owner123    | 店主        |
| photographer | photo123    | 摄影师       |
| customer     | customer123 | 客户        |

## 功能模块

| 模块   | 路径                     | 说明             |
| ---- | ---------------------- | -------------- |
| 工作台  | /admin/dashboard       | 数据概览           |
| 项目管理 | /admin/projects        | 创建和管理摄影项目      |
| 照片管理 | /admin/photos          | 上传和管理照片        |
| 相册管理 | /admin/albums          | 创建和管理相册        |
| 分享管理 | /admin/shares          | 生成分享链接         |
| 套餐管理 | /admin/packages        | 管理摄影套餐         |
| 预约管理 | /admin/bookings        | 管理客户预约         |
| 用户管理 | /admin/users           | 管理系统用户（仅admin） |
| 客户画廊 | /customer/gallery/:key | 通过分享链接访问       |

## 配置说明

### 环境变量

```powershell
# 数据库配置（可选，默认值如下）
$env:PHOTOSTUDIO_DB_SERVER = "localhost"
$env:PHOTOSTUDIO_DB_NAME = "YGGL"
$env:PHOTOSTUDIO_DB_USER = "root"
$env:PHOTOSTUDIO_DB_PASSWORD = "122616"

# 其他配置
$env:PHOTOSTUDIO_SECRET_KEY = "change-this-in-production"
$env:PHOTOSTUDIO_LOG_LEVEL = "INFO"
$env:PHOTOSTUDIO_BASE_URL = "http://127.0.0.1:8888"
$env:PHOTOSTUDIO_FRONTEND_BASE_URL = "http://127.0.0.1:5173"
```

## 排错指南

日志文件位置：

- 后端日志: `backend/logs/backend-console.log`
- 前端日志: `backend/logs/frontend-console.log`

快速查看最近日志：

```powershell
.\check_logs.ps1
```

排查顺序：

1. 页面白屏或前端异常: 先看 `frontend-console.log`
2. 接口 4xx/5xx: 看 `backend-console.log`
3. 接口返回中的 `request_id`，可在后端日志中精确定位同一请求
4. 前端任意页面右下角点击 `日志` 按钮，可查看前端错误与后端最近日志

## 关键文档

- 开发指南: `docs/guides/DEV_GUIDE.md`
- API 文档: `docs/guides/API.md`
- UI 规范: `docs/standards/UI_GUIDELINES.md`
- 任务清单: `docs/planning/TODO.md`
- 运行日志: `docs/logs/`

## 目录结构

```
photostudio_v2/
├── backend/                  # 后端代码
│   ├── app/                  # 应用目录
│   │   ├── models/           # 数据库模型
│   │   ├── routers/          # API路由
│   │   ├── schemas/          # 数据验证
│   │   ├── services/         # 业务逻辑
│   │   ├── utils/            # 工具函数
│   │   ├── config.py         # 配置文件
│   │   ├── database.py       # 数据库连接
│   │   └── main.py           # 入口文件
│   ├── requirements.txt      # 依赖清单
│   └── logs/                 # 日志目录
├── frontend/                 # 前端代码
│   ├── src/                  # 源代码
│   │   ├── views/            # 页面组件
│   │   ├── components/       # 公共组件
│   │   ├── api/              # API请求
│   │   ├── stores/           # 状态管理
│   │   └── router/           # 路由配置
│   └── package.json          # 前端依赖
├── docs/                     # 文档目录
├── setup.ps1                 # 安装脚本
├── run.ps1                   # 启动脚本
└── check_logs.ps1            # 日志查看脚本
```

## 约定

- 所有文本文件使用 UTF-8（无 BOM）
- 前端只展示后端字符串错误字段: `detail` 或 `message`
- 后端必须做权限校验，不能只依赖前端隐藏按钮

