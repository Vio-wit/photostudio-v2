# PhotoStudio v2 操作日志

## 文档信息
- 创建日期：2026-05-09
- 最后更新：2026-05-09
- 当前状态：持续维护中

---

## 2026-05-09 当前排查记录

### 操作类型
- 运行状态确认
- 端口监听检查
- 启停行为确认
- 启动方式说明补充

### 背景
用户反馈页面停留在：

```text
PhotoStudio v2 页面加载中...（如果一直停留，请强刷 Ctrl+F5）
```

同时用户说明已经关闭了之前弹出的运行窗口，不确定服务是否真正结束。

### 本次执行步骤
1. 检查 `python`、`node`、`powershell` 相关进程。
2. 检查 `5173` 与 `8888` 端口是否仍在监听。
3. 直接请求以下地址确认可访问状态：
   - `http://localhost:5173`
   - `http://localhost:8888`
   - `http://localhost:8888/api/health`
4. 结合结果判断是否属于“窗口关闭后服务已停止”。

### 检查结果
- `5173` 未监听。
- `8888` 未监听。
- 上述 3 个地址均请求超时。
- 未发现本项目残留的 `python` 或前端开发服务进程。

### 结论
- 用户关闭运行窗口后，前后端服务已经正确结束。
- 当前再次看到“页面加载中...”不是服务仍在运行，而是旧页面缓存或静态兜底内容残留。
- 项目重新启动后，应通过 `http://localhost:5173` 访问前端，而不是直接打开本地 `index.html` 文件。

### 正确启动方式

```powershell
cd K:\Trae_workk\pyworkkk\photostudio_v2
.\run.ps1
```

### 正确访问地址
- 前端：`http://localhost:5173`
- 后端健康检查：`http://localhost:8888/api/health`
- 后端接口文档：`http://localhost:8888/docs`

### 重要说明
- `http://localhost:8888/` 是后端 API 根地址，显示 JSON 属于正常现象，不是后台管理页面。
- 不应使用 `file:///K:/.../frontend/index.html` 打开前端，否则只会看到静态加载提示。

---

## 历史关键操作摘要

### 已完成
- 建立 FastAPI + Vue 3 + Vite 项目骨架。
- 完成登录、JWT、默认账号初始化。
- 加入后端请求日志、异常日志、`request_id`。
- 加入前端日志面板与日志导出能力。
- 修复项目接口、相册接口、用户接口的多处前后端对齐问题。
- 整理项目 Markdown 文档到 `docs/` 目录。

### 仍需继续处理
- 清理部分页面与文档中的中文乱码。
- 继续逐页联调项目、相册、预约、用户管理等页面。
- 进一步优化启动脚本的 PowerShell 输出噪音。

---

## 常用排查入口
- 前端日志文件：`K:\Trae_workk\pyworkkk\photostudio_v2\backend\logs\frontend-console.log`
- 后端日志文件：`K:\Trae_workk\pyworkkk\photostudio_v2\backend\logs\backend-console.log`
- 结构化日志文件：`K:\Trae_workk\pyworkkk\photostudio_v2\backend\logs\backend.log`

---

## 默认测试账号
| 用户名 | 密码 | 角色 |
|---|---|---|
| admin | admin123 | 管理员 |
| owner | owner123 | 店主 |
| photographer | photo123 | 摄影师 |
| customer | customer123 | 客户 |
