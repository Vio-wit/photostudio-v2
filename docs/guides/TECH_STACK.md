# PhotoStudio v2 技术栈文档

---

## 一、技术架构总览

```
┌─────────────────────────────────────────────────────────────┐
│                      前端层 (Frontend)                      │
│  Vue 3 + Vite + Pinia + Vue Router + TailwindCSS           │
├─────────────────────────────────────────────────────────────┤
│                        API 层 (API)                         │
│                     FastAPI + Uvicorn                       │
├─────────────────────────────────────────────────────────────┤
│                    业务逻辑层 (Service)                      │
│              SQLAlchemy ORM + 自定义服务层                  │
├─────────────────────────────────────────────────────────────┤
│                      数据层 (Database)                      │
│                        MySQL 8.0+                          │
├─────────────────────────────────────────────────────────────┤
│                    AI 分析引擎 (AI Engine)                  │
│                      YOLOv8 + OpenCV                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、后端技术栈

### 2.1 核心框架

| 技术 | 版本 | 说明 |
|------|------|------|
| Python | 3.11+ | 编程语言 |
| FastAPI | 0.100+ | 高性能 Web 框架 |
| Uvicorn | 0.23+ | ASGI 服务器 |
| SQLAlchemy | 2.0+ | ORM 框架 |

### 2.2 数据库

| 技术 | 版本 | 说明 |
|------|------|------|
| MySQL | 8.0+ | 关系型数据库 |
| python-mysql-connector | 8.0+ | MySQL 驱动 |

### 2.3 认证与安全

| 技术 | 说明 |
|------|------|
| PyJWT | JWT Token 生成与验证 |
| passlib + bcrypt | 密码哈希加密 |
| python-multipart | 文件上传支持 |

### 2.4 图像处理

| 技术 | 说明 |
|------|------|
| Pillow (PIL) | 图像处理库 |
| OpenCV | 图像分析、模糊检测 |
| YOLOv8 | 人脸检测、内容识别 |

### 2.5 其他依赖

| 技术 | 说明 |
|------|------|
| python-dotenv | 环境变量管理 |
| python-multipart | 文件上传 |
| loguru | 日志管理 |

### 2.6 后端目录结构

```
backend/
├── app/
│   ├── main.py          # 应用入口，FastAPI 实例创建
│   ├── config.py        # 配置管理（数据库连接、密钥等）
│   ├── database.py      # 数据库连接与会话管理
│   ├── logging_setup.py # 日志配置
│   ├── models/          # SQLAlchemy 模型定义
│   │   ├── __init__.py
│   │   ├── user.py      # 用户模型
│   │   ├── project.py   # 项目模型
│   │   ├── photo.py     # 照片模型
│   │   ├── album.py     # 相册模型
│   │   ├── share.py     # 分享模型
│   │   ├── booking.py   # 预约模型
│   │   ├── package.py   # 套餐模型
│   │   ├── selection.py # 选片记录模型
│   │   └── album_key.py # 相册密钥模型
│   ├── routers/         # API 路由定义
│   │   ├── auth.py      # 认证路由
│   │   ├── users.py     # 用户管理路由
│   │   ├── projects.py  # 项目管理路由
│   │   ├── photos.py    # 照片管理路由
│   │   ├── albums.py    # 相册管理路由
│   │   ├── shares.py    # 分享管理路由
│   │   ├── bookings.py  # 预约管理路由
│   │   ├── packages.py  # 套餐管理路由
│   │   ├── public.py    # 公开接口路由
│   │   └── debug.py     # 调试接口路由
│   ├── schemas/         # Pydantic 数据验证模型
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── photo.py
│   │   ├── album.py
│   │   ├── share.py
│   │   ├── booking.py
│   │   └── package.py
│   ├── services/        # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── deps.py      # 依赖注入（当前用户、数据库会话）
│   │   └── permissions.py # 权限验证逻辑
│   └── utils/           # 工具函数
│       ├── __init__.py
│       ├── image.py     # 图像处理工具（上传、缩略图、分析）
│       └── security.py  # 安全工具（密码哈希、Token生成）
├── requirements.txt     # 依赖清单
├── yolov8n.pt          # YOLOv8 预训练模型
└── logs/               # 日志目录
```

---

## 三、前端技术栈

### 3.1 核心框架

| 技术 | 版本 | 说明 |
|------|------|------|
| Vue | 3.3+ | 渐进式 JavaScript 框架 |
| Vite | 5.0+ | 构建工具 |
| Vue Router | 4.2+ | 路由管理 |
| Pinia | 2.1+ | 状态管理 |
| TailwindCSS | 3.4+ | CSS 框架 |

### 3.2 UI 组件

| 技术 | 说明 |
|------|------|
| Lucide Icons | 图标库 |
| VueUse | 工具函数库 |

### 3.3 HTTP 客户端

| 技术 | 说明 |
|------|------|
| Axios | HTTP 客户端 |

### 3.4 前端目录结构

```
frontend/
├── src/
│   ├── main.js          # 应用入口
│   ├── App.vue          # 根组件
│   ├── router/          # 路由配置
│   │   └── index.js
│   ├── stores/          # Pinia 状态管理
│   │   ├── auth.js      # 认证状态
│   │   └── gallery.js   # 画廊状态
│   ├── views/           # 页面组件
│   │   ├── LoginView.vue
│   │   ├── DashboardView.vue
│   │   ├── ProjectsView.vue
│   │   ├── ProjectView.vue
│   │   ├── PhotosView.vue
│   │   ├── PhotoView.vue
│   │   ├── AlbumsView.vue
│   │   ├── AlbumView.vue
│   │   ├── SharesView.vue
│   │   ├── ShareView.vue
│   │   ├── PackagesView.vue
│   │   ├── PackageView.vue
│   │   ├── BookingsView.vue
│   │   ├── BookingView.vue
│   │   ├── UsersView.vue
│   │   ├── UserView.vue
│   │   ├── GalleryView.vue
│   │   └── LogPanel.vue
│   ├── components/       # 公共组件
│   │   ├── Layout.vue
│   │   ├── Sidebar.vue
│   │   ├── Header.vue
│   │   └── LogPanel.vue
│   └── api/             # API 请求封装
│       ├── axios.js     # Axios 实例配置
│       ├── auth.js
│       ├── users.js
│       ├── projects.js
│       ├── photos.js
│       ├── albums.js
│       ├── shares.js
│       ├── bookings.js
│       ├── packages.js
│       ├── public.js
│       └── debug.js
├── public/              # 静态资源
├── index.html           # HTML 模板
├── vite.config.js       # Vite 配置
└── package.json         # 依赖配置
```

---

## 四、数据库设计

### 4.1 数据库表结构

| 表名 | 说明 | 核心字段 |
|------|------|----------|
| users | 用户表 | id, username, email, phone, password_hash, role, is_active |
| projects | 项目表 | id, name, description, owner_id, status |
| albums | 相册表 | id, name, type, project_id, owner_id, allow_download |
| photos | 照片表 | id, project_id, album_id, owner_id, filename, original_path, thumbnail_path, blur_score, brightness_score, has_face, face_count, content_category |
| shares | 分享表 | id, resource_type, resource_id, owner_id, shared_with_user_id, permission |
| album_keys | 相册密钥表 | id, album_id, key, allow_download, allow_selection, allow_comment, expires_at, is_active |
| selections | 选片记录表 | id, photo_id, album_key_id, is_favorite, is_retouch_candidate, is_rejected |
| packages | 套餐表 | id, name, description, price, duration, photo_count, is_active, owner_id |
| bookings | 预约表 | id, customer_id, customer_name, package_id, photographer_id, photographer_name, booking_time, duration, status, shoot_type, notes, total_amount |

### 4.2 实体关系图

```
users 1 ─── * projects 1 ─── * albums 1 ─── * photos
  │              │                │
  │              │                * album_keys 1 ─── * selections
  │              * shares         │
  * packages                      * shares
  * bookings ◄─────────────────── packages
    │
    * photographers (via photographer_id)
```

---

## 五、API 架构

### 5.1 API 模块划分

| 模块 | 路径前缀 | 说明 |
|------|----------|------|
| 认证 | `/api/auth` | 登录、注册、获取用户信息 |
| 用户管理 | `/api/users` | 用户 CRUD（仅管理员） |
| 项目管理 | `/api/projects` | 项目 CRUD |
| 照片管理 | `/api/photos` | 照片上传、管理、批量操作 |
| 相册管理 | `/api/albums` | 相册 CRUD、密钥管理 |
| 分享管理 | `/api/shares` | 分享创建、查看、删除 |
| 套餐管理 | `/api/packages` | 套餐 CRUD |
| 预约管理 | `/api/bookings` | 预约创建、状态变更 |
| 公共接口 | `/api/public` | 公开访问接口 |

### 5.2 认证机制

- **认证方式**: JWT (JSON Web Token)
- **Token 有效期**: 可配置（默认 24 小时）
- **密码加密**: bcrypt（12 轮）
- **权限验证**: 基于角色的访问控制 (RBAC)

### 5.3 权限级别

| 级别 | 代码 | 权限范围 |
|------|------|----------|
| 查看 | view | 仅可查看资源 |
| 选片 | select | 可进行选片操作 |
| 上传 | upload | 可上传照片 |
| 管理 | manage | 拥有完整管理权限 |

---

## 六、AI 图像分析引擎

### 6.1 分析功能

| 功能 | 技术实现 | 说明 |
|------|----------|------|
| 模糊检测 | Laplacian 算子方差 | 分析照片清晰度 |
| 亮度分析 | HSV 色彩空间 | 评估照片亮度等级 |
| 人脸检测 | YOLOv8 模型 | 检测人脸数量和位置 |
| 内容分类 | YOLOv8 + HSV 混合 | 识别内容类别（flower、bird、animal 等） |

### 6.2 内容分类类别

- flower（花卉）
- bird（鸟类）
- rabbit（兔子）
- dog（狗）
- cat（猫）
- animal（动物）
- plant（植物）
- tree（树木）
- sky（天空）

---

## 七、部署与运行

### 7.1 环境要求

| 环境 | 版本要求 |
|------|----------|
| Python | 3.11+ |
| Node.js | 18+ |
| MySQL | 8.0+ |

### 7.2 启动命令

```bash
# 后端启动
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8888 --reload

# 前端启动
cd frontend
npm install
npm run dev
```

### 7.3 服务地址

| 服务 | 地址 |
|------|------|
| 前端页面 | http://localhost:5173 |
| 后端 API | http://localhost:8888 |
| API 文档 | http://localhost:8888/docs |
| 健康检查 | http://localhost:8888/api/health |

---

**文档版本**: 1.0  
**生成日期**: 2026-05-14