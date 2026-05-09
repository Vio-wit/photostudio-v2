[LOG_ID] BUG-004
[STATUS] FIXED
[TIME] 2026-05-09 17:30
[MODULE] 照片管理、API配置
[PAGE] /admin/photos
[OWNER] Trae

[PRECONDITIONS]
1. 已启动前端和后端服务
2. 后端服务运行在端口 8888
3. 存在测试项目和照片数据

[REPRO_STEPS]
1. 进入照片管理页面
2. 选择项目
3. 观察照片是否显示

[ACTUAL_RESULT]
照片无法显示，图片URL端口错误

[EXPECTED_RESULT]
照片应正确显示

[ERROR_MESSAGE]
图片URL为 http://127.0.0.1:8000/uploads/... 但服务运行在 8888 端口

[ROOT_CAUSE]
配置文件中 BASE_URL 的默认端口为 8000，与实际运行端口 8888 不匹配

[CHANGED_FILES]
- backend/app/config.py

[CHANGE_SUMMARY]
修改 BASE_URL 默认端口从 8000 改为 8888

[VERIFY_STEPS]
1. 进入照片管理页面
2. 选择项目
3. 验证照片是否正确显示

[VERIFY_RESULT]
待验证

[RISKS]
暂无

[NEXT_ACTION]
刷新页面验证

---

[LOG_ID] BUG-005
[STATUS] FIXED
[TIME] 2026-05-09 17:35
[MODULE] 照片管理、API调用
[PAGE] /admin/photos
[OWNER] Trae

[PRECONDITIONS]
1. 已启动前端和后端服务
2. 存在测试项目和相册

[REPRO_STEPS]
1. 进入照片管理页面
2. 选择相册筛选
3. 观察照片是否正确过滤

[ACTUAL_RESULT]
相册筛选功能不生效

[EXPECTED_RESULT]
应根据选择的相册筛选照片

[ERROR_MESSAGE]
None

[ROOT_CAUSE]
photosApi.getByProject 函数只接受一个参数，但前端调用时传递了两个参数（projectId 和 albumId）

[CHANGED_FILES]
- frontend/src/api/photos.js

[CHANGE_SUMMARY]
修改 getByProject 函数支持第二个参数 albumId，并在有 albumId 时添加查询参数

[VERIFY_STEPS]
1. 进入照片管理页面
2. 选择项目
3. 选择相册筛选
4. 验证照片是否按相册正确过滤

[VERIFY_RESULT]
待验证

[RISKS]
暂无

[NEXT_ACTION]
刷新页面验证