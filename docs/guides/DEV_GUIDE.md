# PhotoStudio v2 开发指南

## 文档信息
- 更新时间：2026-05-09
- 适用范围：本地开发、联调、基础回归测试
- 推荐入口：先看本文件，再看 `TRAE_TESTING_GUIDE.md`

---

## 1. 环境准备

### 前置条件
- Windows
- Python 3.11+
- Node.js LTS

### 初始化
```powershell
cd K:\Trae_workk\pyworkkk\photostudio_v2
.\setup.ps1
```

### 环境说明
- 后端虚拟环境：`backend/.venv/`
- 前端依赖目录：`frontend/node_modules/`
- 本项目默认使用本地隔离环境，不依赖全局 Python 包

---

## 2. 启动服务

### 一键启动
```powershell
cd K:\Trae_workk\pyworkkk\photostudio_v2
.\run.ps1
```

### 默认地址
- 前端：`http://127.0.0.1:5173`
- 后端：`http://127.0.0.1:8888`
- API 文档：`http://127.0.0.1:8888/docs`
- 健康检查：`http://127.0.0.1:8888/api/health`

### 日志文件
- 后端控制台日志：`backend/logs/backend-console.log`
- 前端控制台日志：`backend/logs/frontend-console.log`
- 后端结构化日志：`backend/logs/backend.log`

---

## 3. 默认测试账号

| 用户名 | 密码 | 角色 |
| --- | --- | --- |
| `admin` | `admin123` | 管理员 |
| `owner` | `owner123` | 项目拥有者 |
| `photographer` | `photo123` | 摄影师 |
| `customer` | `customer123` | 客户 |

---

## 4. 常用开发流程

### 后端开发
1. 在 `backend/app/models/` 定义数据模型
2. 在 `backend/app/schemas/` 定义请求/响应模式
3. 在 `backend/app/routers/` 增加接口
4. 在 `backend/app/main.py` 注册路由或中间件
5. 启动后访问 `/api/health`、`/docs` 验证结果

### 前端开发
1. 在 `frontend/src/api/` 增加 API 方法
2. 在 `frontend/src/views/` 或 `frontend/src/components/` 修改页面
3. 在 `frontend/src/router/` 检查路由与跳转逻辑
4. 在浏览器中执行最小回归验证
5. 必要时打开日志面板查看前后端日志

### 文档维护
开发完成后，至少同步检查这些文档：
- `docs/planning/TODO.md`
- `docs/logs/DEV_LOG.md`
- `docs/guides/TRAE_TESTING_GUIDE.md`（如果协作规则有变化）

---

## 5. 联调检查清单

每次做完一轮修改，建议至少确认：
- [ ] `http://127.0.0.1:8888/api/health` 返回 200
- [ ] `admin / admin123` 可成功登录
- [ ] 页面不出现 `ERR_CONNECTION_REFUSED`
- [ ] 页面不出现明显的 404、422、CORS 报错
- [ ] 错误提示为可读文本，而不是 `[object Object]`
- [ ] 关键路径修改后已经重新验证

---

## 6. 协作建议

如果你要让 Trae 参与测试和修改，推荐这样使用：
1. 先阅读 [TRAE 测试协作指南](./TRAE_TESTING_GUIDE.md)
2. 每次新会话，把 [Trae 会话启动词](./TRAE_SESSION_PROMPT.md) 作为开场模板
3. 每轮只给 Trae 一个清晰目标，例如“先测用户管理”
4. 要求它按固定模板记录问题、修改和验证结果

---

## 7. 项目结构速览

```text
photostudio_v2/
+- backend/
|  +- app/
|  |  +- models/
|  |  +- routers/
|  |  +- schemas/
|  |  +- services/
|  |  +- utils/
|  +- data/
|  +- uploads/
|  +- logs/
|  +- .venv/
+- frontend/
|  +- src/
|  |  +- api/
|  |  +- components/
|  |  +- router/
|  |  +- stores/
|  |  +- styles/
|  |  +- views/
|  +- public/
+- docs/
|  +- guides/
|  +- logs/
|  +- planning/
|  +- reports/
|  +- standards/
+- run.ps1
+- setup.ps1
```
