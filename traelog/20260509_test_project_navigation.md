[问题编号] TEST-001
[时间] 2026-05-09 15:00
[模块] 项目管理
[页面] /admin/projects, /admin/albums, /admin/photos

[测试目标]
验证项目页跳转到相册页和照片页的默认选中逻辑

[测试步骤]
1. 启动前端开发服务器 (npm run dev)
2. 启动后端服务 (uvicorn)
3. 登录系统 (admin/admin123)
4. 进入项目管理页面
5. 创建测试项目 TestProjectForNavigate
6. 点击项目的"相册管理"按钮跳转
7. 创建测试相册 TestAlbum
8. 返回项目页，点击"照片管理"按钮跳转
9. 验证跳转后项目是否正确选中
10. 测试照片预览功能

[实际现象]
1. 前端登录页面正常显示
2. 项目页跳转相册页时，URL正确携带 project 参数 (?project=3)
3. 相册页正确识别并显示选中的项目名称 (TestProjectForNavigate)
4. 项目页跳转照片页时，URL正确携带 project 参数 (?project=3)
5. 照片页正确识别并显示选中的项目名称 (TestProjectForNavigate)
6. 相册下拉框默认显示"选择相册"（预期行为，未指定相册）
7. 照片缩略图正常显示
8. 照片预览功能正常工作

[问题发现]
1. 后端 schemas/__init__.py 缺少 PhotoBatchDelete 和 PhotoBatchMove 的导出
2. 前端 axios.js 默认API端口配置为8888，与后端实际端口8000不一致
3. 后端 config.py 中 BASE_URL 默认配置为8888，导致照片URL生成错误

[修改文件]
- backend/app/schemas/__init__.py - 添加 PhotoBatchMove, PhotoBatchDelete 导出
- frontend/src/api/axios.js - 修改默认API端口从8888到8000
- backend/app/config.py - 修改 BASE_URL 默认端口从8888到8000

[修改摘要]
1. 修复后端导入错误，添加缺失的 schema 导出
2. 统一前后端API端口配置为8000
3. 修复照片URL生成问题

[验证步骤]
1. 重新启动后端服务
2. 前端登录正常
3. 项目页跳转到相册页时项目选择正确
4. 相册创建功能正常
5. 项目页跳转到照片页时项目选择正确
6. 照片缩略图显示正常
7. 照片预览功能正常

[验证结果]
- 前端能正常显示 ✓
- 登录功能正常 ✓
- 项目页跳转到相册页默认选中正确 ✓
- 相册创建功能正常 ✓
- 项目页跳转到照片页默认选中正确 ✓
- 照片缩略图显示正常 ✓
- 照片预览功能正常 ✓

[剩余风险]
- 尚未测试批量操作功能（移动、删除）
- 尚未测试分享功能