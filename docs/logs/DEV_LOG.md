# PhotoStudio v2 开发日志

## 2026-05-09 14:02:35
### 本轮修复记录

#### 目标
- 修复本地启动、登录、跨域、接口调用不稳定的问题
- 优化项目页跳转后的默认选中逻辑
- 增强日志能力，方便后续排错
- 清理前端部分高频 422 报错

#### 已完成
- 修复前端 `axios` 文件 BOM 导致的模块解析异常
- 统一本地开发地址到 `127.0.0.1`
- 修复前后端 `localhost` / `127.0.0.1` 混用导致的 CORS 和连接问题
- 修复登录链路，确认 `POST /api/auth/login` 正常返回 `200`
- 补充 `favicon` 资源，清理浏览器无关 `404`
- 重写用户管理页面，编辑用户时不再提交空密码
- 增加用户密码前端校验，避免 `422 body.password`
- 重写相册页和照片页
- 支持从项目页点击后默认选中对应项目
- 支持从相册进入照片页时默认带入对应相册
- 未选择项目或相册时，创建/上传前先弹窗提示
- 将项目页跳转由整页刷新改为路由跳转
- 修复照片上传接口参数接收方式
- 修复照片批量移动和批量删除接口请求体接收方式
- 升级后端日志为结构化 JSON 日志
- 增加日志轮转，单文件 50MB，保留 7 份
- 增加基础敏感信息脱敏
- 扩展日志面板，支持查看：
- 前端本地日志
- 前端开发日志
- 后端结构化日志
- 后端控制台日志
- 将相册分享访问链接改为统一读取前端地址配置

#### 影响文件
- `frontend/src/api/axios.js`
- `frontend/src/views/UserView.vue`
- `frontend/src/views/PhotoView.vue`
- `frontend/src/views/AlbumView.vue`
- `frontend/src/views/ProjectView.vue`
- `frontend/src/views/ShareView.vue`
- `frontend/src/components/LogPanel.vue`
- `frontend/index.html`
- `frontend/vite.config.js`
- `frontend/public/favicon.svg`
- `frontend/public/favicon.ico`
- `backend/app/main.py`
- `backend/app/config.py`
- `backend/app/logging_setup.py`
- `backend/app/routers/albums.py`
- `backend/app/routers/photos.py`
- `backend/app/schemas/photo.py`
- `run.ps1`

#### 验证结果
- 后端语法检查通过：`py_compile`
- 前端构建通过：`npm run build`
- 健康检查通过：`GET /api/health`
- 登录接口通过：`POST /api/auth/login`
- `favicon.ico` 可正常返回
- 项目已通过 `run.ps1` 重启

#### 已知后续项
- 仍有部分旧页面和旧文档残留乱码文案，需要继续清理
- 分享页和部分旧视图仍值得做一次完整回归
- 日志能力还可以继续补 `request_id` 过滤和审计日志

---

## 历史阶段概览

### 阶段 1
- 完成前后端项目骨架初始化
- 建立 `setup.ps1` 和 `run.ps1`
- 建立健康检查接口

### 阶段 2
- 完成登录、注册、当前用户接口
- 初始化默认账号
- 建立基础权限控制

### 阶段 3
- 完成项目 CRUD
- 完成分享 CRUD
- 建立项目级权限校验

### 阶段 4
- 完成相册 CRUD
- 完成相册密钥生成、停用、重置
- 完成公共密钥访问接口

### 阶段 5
- 完成照片上传、缩略图、亮度/模糊分析
- 完成照片列表、删除、批量操作接口

### 阶段 6
- 完成客户选片基础功能
- 完成选片记录保存和查询

### 阶段 7
- 完成套餐和预约功能
- 完成预约状态流转

### 阶段 8
- 完成管理端主要页面
- 完成路由守卫和基础体验优化
