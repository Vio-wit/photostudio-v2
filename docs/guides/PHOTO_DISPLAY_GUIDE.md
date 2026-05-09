# 照片显示功能实现指南

## 1. 功能概述

本系统的照片显示功能负责处理照片的上传、存储、URL生成和前端展示。完整流程包括：

- 照片上传与存储
- 缩略图生成
- 图片URL生成
- 前端展示

## 2. 架构设计

### 2.1 整体流程

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   前端上传      │ ──▶ │   后端API处理   │ ──▶ │   文件系统存储   │
│   PhotoView.vue │     │   photos.py     │     │   UPLOAD_DIR    │
└─────────────────┘     └─────────────────┘     └─────────────────┘
       │                          │
       │                          ▼
       │                 ┌─────────────────┐
       │                 │   数据库记录    │
       │                 │   Photo Model   │
       │                 └─────────────────┘
       │                          │
       │                          ▼
       │                 ┌─────────────────┐
       │                 │   URL生成       │
       │                 │   get_photo_url │
       │                 └─────────────────┘
       │                          │
       ▼                          │
┌─────────────────┐     ┌─────────────────┐
│   前端展示      │ ◀── │   API响应      │
│   <img>标签     │     │   original_url │
└─────────────────┘     │   thumbnail_url│
                        └─────────────────┘
```

### 2.2 关键组件

| 组件 | 文件路径 | 职责 |
|------|----------|------|
| 上传API | `backend/app/routers/photos.py` | 处理照片上传请求 |
| 图片工具 | `backend/app/utils/image.py` | 文件保存、缩略图生成、URL生成 |
| 数据库模型 | `backend/app/models/photo.py` | 照片数据持久化 |
| 前端视图 | `frontend/src/views/PhotoView.vue` | 照片列表展示和预览 |
| 静态文件服务 | `backend/app/main.py` | 提供图片文件访问 |

## 3. 后端实现

### 3.1 照片上传流程

**文件**: `backend/app/routers/photos.py`

```python
async def upload_photo(
    project_id: int,
    album_id: int | None = Form(default=None),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # 1. 权限验证
    project = get_project_or_404_with_permission(project_id, current_user, db, require_upload=True)
    
    # 2. 文件验证
    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(file_bytes) > MAX_FILE_SIZE:  # 20MB
        raise HTTPException(status_code=400, detail="File too large")
    
    # 3. 保存原始文件
    relative_path, full_path = save_uploaded_file(file_bytes, project_id, file.filename)
    
    # 4. 生成缩略图
    thumbnail_path = generate_thumbnail(full_path, project_id)
    
    # 5. 图片质量分析
    analysis_result = analyze_image(full_path)
    
    # 6. 保存到数据库
    photo = Photo(
        project_id=project_id,
        album_id=album_id,
        owner_id=current_user.id,
        filename=file.filename,
        original_path=relative_path,
        thumbnail_path=thumbnail_path,
        # ... 其他字段
    )
    db.add(photo)
    db.commit()
    
    # 7. 返回响应（包含URL）
    return {
        "success": True,
        "data": prepare_photo_response(photo),
    }
```

### 3.2 图片URL生成

**文件**: `backend/app/utils/image.py`

```python
def get_photo_url(relative_path: str | None) -> str | None:
    """
    根据相对路径生成可访问的图片URL
    
    参数:
        relative_path: 存储在数据库中的相对路径，如 "project_1/photo_abc123.jpg"
    
    返回:
        完整URL，如 "http://127.0.0.1:8000/uploads/project_1/photo_abc123.jpg"
    """
    if not relative_path:
        return None
    return f"{BASE_URL}/uploads/{relative_path}"
```

**关键配置**: `backend/app/config.py`

```python
# 必须确保此URL与后端实际运行地址一致
BASE_URL = os.getenv("PHOTOSTUDIO_BASE_URL", "http://127.0.0.1:8000")
```

### 3.3 静态文件服务

**文件**: `backend/app/main.py`

```python
# 将 /uploads 路径映射到文件系统的上传目录
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
```

这使得前端可以直接通过 `http://localhost:8000/uploads/project_1/xxx.jpg` 访问图片。

### 3.4 照片响应预处理

**文件**: `backend/app/routers/photos.py`

```python
def prepare_photo_response(photo: Photo):
    """
    将数据库照片对象转换为包含URL的响应数据
    """
    data = PhotoRead.model_validate(photo).model_dump()
    data["original_url"] = get_photo_url(photo.original_path)
    data["thumbnail_url"] = get_photo_url(photo.thumbnail_path)
    return data
```

## 4. 前端实现

### 4.1 获取照片列表

**文件**: `frontend/src/views/PhotoView.vue`

```javascript
const loadPhotos = async () => {
    if (!selectedProject.value) {
        photos.value = [];
        return;
    }

    try {
        const response = await photosApi.getByProject(selectedProject.value);
        if (response.success) {
            photos.value = response.data;
            // response.data 结构:
            // [{ id, filename, original_url, thumbnail_url, ... }, ...]
        }
    } catch (error) {
        console.error("Failed to load photos:", error);
    }
};
```

### 4.2 显示照片缩略图

**文件**: `frontend/src/views/PhotoView.vue`

```vue
<div class="photo-grid">
    <div
        v-for="photo in filteredPhotos"
        :key="photo.id"
        class="photo-card"
        :class="{ selected: selectedPhotos.includes(photo.id) }"
        @click="toggleSelect(photo.id)"
    >
        <div class="photo-thumbnail">
            <img 
                :src="photo.thumbnail_url" 
                :alt="photo.filename"
                @error="handleImageError($event)"
            />
            <!-- 质量标签 -->
            <div v-if="photo.is_blurry" class="badge blur">模糊</div>
            <div v-if="photo.brightness_level === 'dark'" class="badge dark">偏暗</div>
            <div v-if="photo.brightness_level === 'bright'" class="badge bright">偏亮</div>
        </div>
        <div class="photo-info">
            <div class="photo-name">{{ photo.filename }}</div>
            <div class="photo-size">{{ formatSize(photo.file_size) }}</div>
        </div>
        <div class="photo-actions">
            <button class="btn-icon" @click.stop="viewOriginal(photo)">预览</button>
            <button class="btn-icon" @click.stop="deletePhoto(photo.id)">删除</button>
        </div>
    </div>
</div>
```

### 4.3 预览原图

**文件**: `frontend/src/views/PhotoView.vue`

```vue
<!-- 预览弹窗 -->
<div v-if="showPreviewModal" class="modal-overlay" @click.self="showPreviewModal = false">
    <div class="preview-modal">
        <img 
            :src="previewPhoto?.original_url" 
            :alt="previewPhoto?.filename"
            @error="handlePreviewError"
        />
        <button class="close-btn" @click="showPreviewModal = false">关闭</button>
    </div>
</div>
```

```javascript
const viewOriginal = (photo) => {
    previewPhoto.value = photo;
    showPreviewModal.value = true;
};

const handleImageError = (event) => {
    console.error("Image load failed:", event.target.src);
    event.target.src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200' viewBox='0 0 200 200'%3E%3Crect fill='%23f3f4f6' width='200' height='200'/%3E%3Ctext fill='%239ca3af' font-family='sans-serif' font-size='14' x='50%25' y='50%25' text-anchor='middle' dy='.3em'%3E图片加载失败%3C/text%3E%3C/svg%3E";
};
```

### 4.4 API调用封装

**文件**: `frontend/src/api/photos.js`

```javascript
import apiClient from "./axios";

export const photosApi = {
    async getByProject(projectId) {
        const response = await apiClient.get(`/api/projects/${projectId}/photos`);
        return response.data;
    },
    
    async upload(projectId, formData) {
        const response = await apiClient.post(`/api/projects/${projectId}/photos/upload`, formData, {
            headers: {
                "Content-Type": "multipart/form-data",
            },
        });
        return response.data;
    },
    
    // ... 其他方法
};
```

## 5. 配置说明

### 5.1 后端配置

**文件**: `backend/app/config.py`

| 配置项 | 环境变量 | 默认值 | 说明 |
|--------|----------|--------|------|
| `BASE_URL` | `PHOTOSTUDIO_BASE_URL` | `http://127.0.0.1:8000` | 后端服务地址，用于生成图片URL |
| `UPLOAD_DIR` | `PHOTOSTUDIO_UPLOAD_DIR` | `./uploads` | 照片存储目录 |
| `FRONTEND_BASE_URL` | `PHOTOSTUDIO_FRONTEND_BASE_URL` | `http://127.0.0.1:5173` | 前端地址 |

### 5.2 前端配置

**文件**: `frontend/src/api/axios.js`

```javascript
function getDefaultApiBaseUrl() {
    const protocol = window.location.protocol || "http:";
    const hostname = window.location.hostname || "127.0.0.1";
    // 必须与后端实际运行端口一致
    return `${protocol}//${hostname}:8000`;
}

const apiClient = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || getDefaultApiBaseUrl(),
    // ...
});
```

**环境变量方式**: 创建 `.env` 文件

```env
VITE_API_BASE_URL=http://localhost:8000
```

## 6. 常见问题排查

### 6.1 图片无法显示

| 现象 | 可能原因 | 解决方案 |
|------|----------|----------|
| 控制台显示 404 | 图片文件不存在 | 检查上传目录是否有文件 |
| 控制台显示 403 | 权限不足 | 检查文件权限设置 |
| 控制台显示 ERR_CONNECTION_REFUSED | 后端未启动或端口错误 | 确认后端运行状态和端口配置 |
| 图片URL显示 8888 端口 | `BASE_URL` 配置错误 | 修改 `config.py` 中的 `BASE_URL` |
| 前端API请求到 8888 | axios 配置错误 | 修改 `axios.js` 中的端口 |

### 6.2 上传失败

| 错误信息 | 原因 | 解决方案 |
|---------|------|----------|
| "File too large" | 文件超过20MB限制 | 压缩图片或修改 `MAX_FILE_SIZE` |
| "Empty file" | 上传空文件 | 选择有效图片文件 |
| "Access forbidden" | 无上传权限 | 检查用户权限 |

### 6.3 后端启动失败

| 错误 | 原因 | 解决方案 |
|------|------|----------|
| `ImportError: cannot import name 'PhotoBatchDelete'` | schema 导出缺失 | 在 `schemas/__init__.py` 中添加导出 |
| `PermissionError` | 上传目录无写入权限 | 检查 `UPLOAD_DIR` 权限 |

## 7. 测试验证清单

- [ ] 前端能正常加载照片列表
- [ ] 缩略图能正常显示
- [ ] 点击预览能查看原图
- [ ] 图片URL正确指向后端地址
- [ ] 上传新照片后能立即显示
- [ ] 图片错误时有占位图显示

## 8. 部署注意事项

### 8.1 开发环境

```bash
# 后端启动
cd backend
.venv/Scripts/uvicorn.exe app.main:app --host 0.0.0.0 --port 8000 --reload

# 前端启动
cd frontend
npm run dev
```

### 8.2 生产环境

1. 设置正确的 `BASE_URL` 环境变量
2. 确保上传目录有足够的存储空间
3. 配置反向代理（如Nginx）处理静态文件
4. 启用HTTPS时更新 `BASE_URL` 为 `https://` 协议

---

**最后更新**: 2026-05-09