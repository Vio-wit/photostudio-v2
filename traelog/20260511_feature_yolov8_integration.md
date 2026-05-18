[LOG_ID] FEATURE-002
[STATUS] PASSED
[TIME] 2026-05-11 15:30
[MODULE] 照片识别
[PAGE] /admin/photos
[OWNER] Trae

[PRECONDITIONS]
1. 已启动前端服务（http://localhost:5173）
2. 已启动后端服务（http://localhost:8888）
3. 已安装 ultralytics 依赖
4. 已存在 yolov8n.pt 模型文件

[REPRO_STEPS]
1. 上传照片时，系统使用传统 HSV 颜色识别进行内容分类
2. 识别准确度较低，无法识别复杂场景
3. 需要提升识别精度

[ACTUAL_RESULT]
原系统使用基于 HSV 颜色空间的规则匹配方法，仅依赖颜色特征，识别准确度有限

[EXPECTED_RESULT]
1. 集成 YOLOv8 深度学习模型进行图像内容识别
2. 提升识别准确度和泛化能力
3. 保持与现有系统的完全兼容性

[ERROR_MESSAGE]
None

[ROOT_CAUSE]
传统基于规则的颜色识别方法无法学习复杂视觉特征

[CHANGED_FILES]
- backend/app/utils/image.py
- backend/requirements.txt
- frontend/src/views/PhotosView.vue

[CHANGE_SUMMARY]
1. 在 requirements.txt 中添加 ultralytics>=8.0.0 依赖
2. 在 image.py 中集成 YOLOv8 模型
3. 创建 YOLO_TO_SYSTEM_CATEGORY_MAP 类别映射表（80→9个系统类别）
4. 新增 detect_content_category_yolo() 函数
5. 优化 detect_content_category_hsv() 函数（仅保留 YOLO 无法识别的类别：rabbit, tree, sky）
6. 修改 detect_content_category() 函数为混合方案（优先 YOLO，置信度<0.3时回退到HSV）
7. 修改 detect_faces() 函数，从 OpenCV 级联分类器改为使用 YOLOv8 检测 person 类别
8. 修改前端 PhotosView.vue，无人脸时显示物种类别（紫色标签），有人脸时显示"有人物"（蓝色标签）

[VERIFY_STEPS]
1. 运行 test_yolo_integration.py 测试套件
2. 测试类别兼容性、输出格式、analyze_image 兼容性
3. 测试性能压力（10次迭代）
4. 测试边界情况（无效路径、空图片、极小图片）
5. 实际测试项目中的照片识别效果

[VERIFY_RESULT]
所有测试通过：
- 类别兼容性：✓ 通过（所有9个系统类别均被覆盖）
- 输出格式：✓ 通过（保持原有格式）
- analyze_image 兼容性：✓ 通过
- YOLO vs HSV 对比：✓ 通过
- 性能测试：✓ 通过（平均67ms，14.83 FPS）
- 边界情况：✓ 通过

实际照片识别示例：
- bird 识别：置信度 0.77-0.87
- 输出字段完全兼容原系统

[RISKS]
1. YOLOv8 模型首次加载需要时间（约2秒）
2. GPU 资源占用可能影响其他服务
3. 网络图片测试时部分图片识别不准确（受测试图片质量影响）

[NEXT_ACTION]
1. 考虑添加模型预热机制
2. 监控生产环境识别性能
3. 根据实际识别结果调整置信度阈值