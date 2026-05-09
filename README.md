# PhotoStudio v2

## 快速开始

```powershell
cd K:\Trae_workk\pyworkkk\photostudio_v2
.\setup.ps1
.\run.ps1
```

- 前端: http://localhost:5173
- 后端: http://localhost:8888
- 健康检查: http://localhost:8888/api/health
- Swagger: http://localhost:8888/docs

## 默认账号

- admin / admin123
- owner / owner123
- photographer / photo123
- customer / customer123

## 关键文档

- 计划: `..\photostudio_v2_plan.md`
- 开发指南: `docs/guides/DEV_GUIDE.md`
- API 文档: `docs/guides/API.md`
- UI 规范: `docs/standards/UI_GUIDELINES.md`
- 任务清单: `docs/planning/TODO.md`
- 运行/维护日志: `docs/logs/`
- 本次操作总结: `docs/reports/SESSION_SUMMARY_2026-05-09.md`

## 排错指南（重要）

`run.ps1` 启动后会把日志写入：

- `backend/logs/backend-console.log`
- `backend/logs/frontend-console.log`

快速查看最近日志：

```powershell
.\check_logs.ps1
```

建议排查顺序：

1. 页面白屏或前端异常: 先看 `frontend-console.log`
2. 接口 4xx/5xx: 看 `backend-console.log`
3. 接口返回中的 `request_id`，可在后端日志中精确定位同一请求
4. 前端任意页面右下角点击 `日志` 按钮，可查看前端错误与后端最近日志

## 约定

- 所有文本文件使用 UTF-8（无 BOM）
- 前端只展示后端字符串错误字段: `detail` 或 `message`
- 后端必须做权限校验，不能只依赖前端隐藏按钮
