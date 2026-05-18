[LOG_ID] FEATURE-001
[STATUS] PASSED
[TIME] 2026-05-11 09:30
[MODULE] 照片管理
[PAGE] /admin/photos
[OWNER] Trae

[PRECONDITIONS]
1. 已启动前端服务（http://localhost:5173）
2. 已启动后端服务（http://localhost:8888）
3. 已使用 admin / admin123 登录
4. 已存在测试项目和测试相册，包含多张测试照片

[REPRO_STEPS]
1. 进入照片管理页面
2. 选择测试项目和相册
3. 查看照片展示效果
4. 测试筛选功能

[ACTUAL_RESULT]
原界面只有单个下拉框筛选，照片只显示部分标签，标签位置在左上角

[EXPECTED_RESULT]
1. 筛选面板改为三行垂直排列，虚线分隔
2. 三个筛选维度：人物（有/无）、曝光（亮调/正常/暗调）、清晰度（清晰/模糊）
3. 照片右上角显示三个维度的标签
