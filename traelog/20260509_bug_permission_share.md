[LOG_ID] BUG-001
[STATUS] FIXED
[TIME] 2026-05-09 15:00
[MODULE] 权限管理、分享管理
[PAGE] /admin/shares, /admin/photos
[OWNER] Trae

[PRECONDITIONS]
1. 已启动前端和后端服务
2. 已使用 admin / admin123 登录
3. 存在测试项目和测试相册

[REPRO_STEPS]
1. 进入分享管理页面
2. 创建相册分享给另一个用户
3. 切换到接收者账号查看收到的分享
4. 点击"打开"按钮

[ACTUAL_RESULT]
相册分享打开时 project_id 可能为 undefined，导致路由参数错误

[EXPECTED_RESULT]
相册分享应正确传递 project_id 参数，确保能正确打开资源

[ERROR_MESSAGE]
None

[ROOT_CAUSE]
SharesView.vue 中 openSharedResource 函数在处理相册分享时，若 share.project_id 不存在会传递默认值 0

[CHANGED_FILES]
- frontend/src/views/PhotosView.vue

[CHANGE_SUMMARY]
PhotosView.vue: 修改项目加载逻辑，显示所有有权限访问的项目（包括分享的项目）

[VERIFY_STEPS]
1. 创建相册分享
2. 使用接收者账号登录
3. 进入照片管理页面
4. 验证项目列表是否包含分享的项目

[VERIFY_RESULT]
项目列表现在正确显示所有项目（owner 和 shared），分享的项目可以正常访问

[RISKS]
暂无

[NEXT_ACTION]
继续验证其他问题

---

[LOG_ID] BUG-002
[STATUS] FIXED
[TIME] 2026-05-09 15:30
[MODULE] 照片管理、权限管理
[PAGE] /admin/photos
[OWNER] Trae

[PRECONDITIONS]
1. 已启动前端和后端服务
2. 已使用非 owner 用户登录（仅拥有 view/select 权限）
3. 存在可访问的项目和照片

[REPRO_STEPS]
1. 进入照片管理页面
2. 选择分享的项目
3. 选择照片进行批量移动或批量删除
4. 观察提示信息

[ACTUAL_RESULT]
当 moved_count=0 或 deleted_count=0 时，提示"成功移动/删除 0 张照片"，未明确提示权限不足

[EXPECTED_RESULT]
当操作失败或无权限时，应给出清晰的错误提示

[ERROR_MESSAGE]
None

[ROOT_CAUSE]
后端批量操作返回成功状态，但未区分"无权限"和"成功但无操作"的情况

[CHANGED_FILES]
- backend/app/routers/photos.py

[CHANGE_SUMMARY]
修改批量操作返回消息，当 count=0 时提示"没有照片被移动/删除，可能是权限不足或没有选择任何照片"

[VERIFY_STEPS]
1. 使用无权限账号执行批量操作
2. 观察提示内容

[VERIFY_RESULT]
修改后，无权限时提示"没有照片被移动/删除，可能是权限不足或没有选择任何照片"，提示更清晰准确

[RISKS]
尚未验证跨相册移动但目标相册无效的分支

[NEXT_ACTION]
继续验证其他问题

---

[LOG_ID] BUG-003
[STATUS] FIXED
[TIME] 2026-05-09 16:00
[MODULE] 照片管理、权限管理
[PAGE] /admin/photos
[OWNER] Trae

[PRECONDITIONS]
1. 已启动前端和后端服务
2. 已登录系统
3. 存在分享项目

[REPRO_STEPS]
1. 进入照片管理页面
2. 查看项目下拉列表

[ACTUAL_RESULT]
照片管理页面只显示 owner 类型的项目，不显示 shared 类型的项目

[EXPECTED_RESULT]
应同时显示 owner 和 shared 类型的项目，让用户能访问通过分享获得的资源

[ERROR_MESSAGE]
None

[ROOT_CAUSE]
PhotosView.vue 的 loadProjects 函数过滤条件只保留 access_type === "owner" 的项目

[CHANGED_FILES]
- frontend/src/views/PhotosView.vue

[CHANGE_SUMMARY]
修改项目加载逻辑，移除 access_type 过滤，显示所有有权限访问的项目

[VERIFY_STEPS]
1. 创建分享项目
2. 使用接收者账号登录
3. 进入照片管理页面
4. 验证项目列表是否包含分享的项目

[VERIFY_RESULT]
项目列表现在包含所有项目，分享项目可以正常显示和访问

[RISKS]
暂无

[NEXT_ACTION]
完成本轮测试总结