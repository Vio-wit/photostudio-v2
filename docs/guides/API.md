# PhotoStudio v2 API 文档（当前实现）

## Base URL
- `http://localhost:8888`

## 统一返回格式

### 成功
```json
{
  "success": true,
  "data": {},
  "message": "..."
}
```

### 失败
```json
{
  "success": false,
  "detail": "..."
}
```

---

## 1. Health 健康检查

### GET /api/health
- **说明**: 服务健康检查
- **认证**: 否
- **返回示例**:
```json
{
  "success": true,
  "data": { "status": "ok" },
  "message": "service is healthy"
}
```

---

## 2. Auth 认证模块

### POST /api/auth/register
- **说明**: 用户注册
- **认证**: 否
- **请求体**:
```json
{
  "username": "newuser",
  "password": "test1234",
  "role": "customer",
  "email": null,
  "phone": null
}
```
- **角色可选值**: `admin`, `owner`, `photographer`, `customer`

### POST /api/auth/login
- **说明**: 用户登录
- **认证**: 否
- **请求体**:
```json
{
  "username": "admin",
  "password": "admin123"
}
```
- **返回**:
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user": {
      "id": 1,
      "username": "admin",
      "role": "admin"
    }
  },
  "message": "Login successful"
}
```

### GET /api/auth/me
- **说明**: 获取当前用户信息
- **认证**: 是（Bearer Token）
- **Header**:
```text
Authorization: Bearer <access_token>
```

---

## 3. Projects 项目模块

### GET /api/projects
- **说明**: 获取我的项目和分享给我的项目
- **认证**: 是（Bearer Token）
- **返回**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "婚纱照项目",
      "owner_id": 1,
      "status": "active",
      "access_type": "owner",
      "permission": "manage"
    }
  ],
  "message": "Projects fetched successfully"
}
```

### POST /api/projects
- **说明**: 创建新项目
- **认证**: 是（Bearer Token）
- **请求体**:
```json
{
  "name": "My Project",
  "description": "Description"
}
```

### GET /api/projects/{id}
- **说明**: 获取单个项目详情
- **认证**: 是（Bearer Token）
- **权限**: 所有者或分享用户

### PUT /api/projects/{id}
- **说明**: 更新项目
- **认证**: 是（Bearer Token）
- **权限**: 所有者或 `manage` 权限

### DELETE /api/projects/{id}
- **说明**: 删除项目
- **认证**: 是（Bearer Token）
- **权限**: 仅所有者

---

## 4. Shares 分享模块

### POST /api/shares
- **说明**: 创建或更新分享
- **认证**: 是（Bearer Token）
- **请求体**:
```json
{
  "resource_type": "project",
  "resource_id": 1,
  "shared_with_username": "customer",
  "permission": "view"
}
```
- **权限可选值**: `view`, `select`, `upload`, `manage`

### GET /api/shares/mine
- **说明**: 获取我分享给别人的内容
- **认证**: 是（Bearer Token）

### GET /api/shares/received
- **说明**: 获取别人分享给我的内容
- **认证**: 是（Bearer Token）

### DELETE /api/shares/{id}
- **说明**: 删除分享
- **认证**: 是（Bearer Token）
- **权限**: 仅所有者

---

## 默认账号
- `admin / admin123`
- `owner / owner123`
- `photographer / photo123`
- `customer / customer123`

---

## 相册 API
### GET /api/projects/{project_id}/albums
- **说明**: 获取项目下的所有相册
- **认证**: 是（Bearer Token）

### POST /api/projects/{project_id}/albums
- **说明**: 创建新相册
- **认证**: 是（Bearer Token）
- **请求体**:
  ```json
  {
    "name": "My Album",
    "type": "custom",
    "allow_download": true
  }
  ```

### GET /api/albums/{album_id}
- **说明**: 获取单个相册详情
- **认证**: 是（Bearer Token）

### PUT /api/albums/{album_id}
- **说明**: 更新相册
- **认证**: 是（Bearer Token）

### DELETE /api/albums/{album_id}
- **说明**: 删除相册
- **认证**: 是（Bearer Token）

## 相册密钥 API
### POST /api/albums/{album_id}/keys
- **说明**: 创建相册密钥
- **认证**: 是（Bearer Token）
- **请求体**:
  ```json
  {
    "allow_download": true,
    "allow_selection": true,
    "allow_comment": true,
    "expires_at": null
  }
  ```

### GET /api/albums/{album_id}/keys
- **说明**: 获取相册的所有密钥
- **认证**: 是（Bearer Token）

### POST /api/album-keys/{key_id}/disable
- **说明**: 停用相册密钥
- **认证**: 是（Bearer Token）

### POST /api/album-keys/{key_id}/reset
- **说明**: 重置相册密钥
- **认证**: 是（Bearer Token）

## 公共密钥访问 API（无需认证）
### POST /api/public/album/access
- **说明**: 通过密钥访问相册
- **认证**: 否
- **请求体**:
  ```json
  { "key": "YOUR_KEY" }
  ```

### GET /api/public/album/{key}
- **说明**: 获取公开相册信息
- **认证**: 否

### GET /api/public/album/{key}/photos
- **说明**: 获取公开相册的照片
- **认证**: 否

### GET /api/public/album/{key}/selections
- **说明**: 获取公开相册的选片记录
- **认证**: 否

### POST /api/public/photos/{photo_id}/selection
- **说明**: 保存公开相册的选片记录
- **认证**: 否

### GET /api/public/album/{key}/summary
- **说明**: 获取公开相册的摘要信息
- **认证**: 否

## 5. Photos 照片模块

### GET /api/projects/{project_id}/photos
- **说明**: 获取项目下的所有照片
- **认证**: 是（Bearer Token）
- **参数**: 
  - `album_id`: 可选，按相册筛选
- **返回示例**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "filename": "photo.jpg",
      "original_url": "http://localhost:8888/uploads/photos/project_1/abc123.jpg",
      "thumbnail_url": "http://localhost:8888/uploads/photos/project_1/abc123_thumb.jpg",
      "is_blurry": false,
      "brightness_level": "normal",
      "analysis_status": "done"
    }
  ],
  "message": "Photos fetched successfully"
}
```

### POST /api/projects/{project_id}/photos/upload
- **说明**: 上传照片
- **认证**: 是（Bearer Token）
- **Content-Type**: multipart/form-data
- **参数**:
  - `album_id`: 可选，相册ID
  - `file`: 图片文件（支持 jpg, jpeg, png, webp）
- **返回示例**:
```json
{
  "success": true,
  "data": {
    "id": 1,
    "filename": "photo.jpg",
    "original_url": "http://localhost:8888/uploads/photos/project_1/abc123.jpg",
    "thumbnail_url": "http://localhost:8888/uploads/photos/project_1/abc123_thumb.jpg",
    "is_blurry": false,
    "brightness_level": "normal",
    "analysis_status": "done"
  },
  "message": "Photo uploaded successfully"
}
```

### GET /api/photos/{photo_id}
- **说明**: 获取单个照片详情
- **认证**: 是（Bearer Token）

### PUT /api/photos/{photo_id}
- **说明**: 更新照片（如移动到相册）
- **认证**: 是（Bearer Token）
- **请求体**:
```json
{
  "album_id": 1,
  "is_deleted": false
}
```

### DELETE /api/photos/{photo_id}
- **说明**: 删除照片（软删除）
- **认证**: 是（Bearer Token）
- **权限**: 仅所有者

### POST /api/photos/batch-move
- **说明**: 批量移动照片到相册
- **认证**: 是（Bearer Token）
- **请求体**:
```json
{
  "photo_ids": [1, 2, 3],
  "album_id": 1
}
```

### POST /api/photos/batch-delete
- **说明**: 批量删除照片（软删除）
- **认证**: 是（Bearer Token）
- **请求体**:
```json
{
  "photo_ids": [1, 2, 3]
}
```

---

## 相册选片相关接口

### 获取相册的选片记录（需要认证）
`GET /api/albums/{album_id}/selections`

说明：获取相册的所有选片记录，需要对相册有访问权限

响应示例：
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "photo_id": 1,
      "album_key_id": 1,
      "visitor_name": "客户A",
      "is_favorite": true,
      "is_retouch_candidate": false,
      "is_rejected": false,
      "comment": null,
      "created_at": "2026-05-09T00:00:00",
      "updated_at": "2026-05-09T00:00:00",
      "key": "ABC123",
      "photo_filename": "photo1.jpg"
    }
  ],
  "message": "Selections fetched successfully"
}
```

### 获取相册选片统计摘要（需要认证）
`GET /api/albums/{album_id}/selections/summary`

说明：获取相册选片的统计摘要

响应示例：
```json
{
  "success": true,
  "data": {
    "total_photos": 10,
    "selected_photos": 5,
    "favorite_photos": 3,
    "retouch_candidate_photos": 2,
    "rejected_photos": 1,
    "total_selections": 8
  },
  "message": "Selections summary fetched successfully"
}
```

---

## 公共选片接口（无需认证）

### 获取公开相册的选片记录
`GET /api/public/album/{key}/selections`

说明：获取通过密钥访问的相册的选片记录

### 保存公开相册的选片记录
`POST /api/public/photos/{photo_id}/selection`

请求体：
```json
{
  "key": "ABC123",
  "visitor_name": "客户A",
  "is_favorite": true,
  "is_retouch_candidate": false,
  "is_rejected": false,
  "comment": null
}
```

响应示例：
```json
{
  "success": true,
  "data": {
    "id": 1,
    "photo_id": 1,
    "album_key_id": 1,
    "visitor_name": "客户A",
    "is_favorite": true,
    "is_retouch_candidate": false,
    "is_rejected": false,
    "comment": null,
    "created_at": "2026-05-09T00:00:00",
    "updated_at": "2026-05-09T00:00:00"
  },
  "message": "Selection saved successfully"
}
```

---

## Packages 套餐管理

### GET /api/packages
- **说明**: 获取套餐列表
- **认证**: 是
- **权限**: 普通用户可以看到活跃套餐，管理员和所有者可以看到所有套餐

### POST /api/packages
- **说明**: 创建新套餐
- **认证**: 是
- **请求体**:
```json
{
  "name": "基础写真套餐",
  "description": "提供基础拍摄服务",
  "price": 599,
  "duration": 120,
  "photo_count": 50,
  "is_active": true
}
```

### GET /api/packages/{package_id}
- **说明**: 获取单个套餐详情
- **认证**: 是

### PUT /api/packages/{package_id}
- **说明**: 更新套餐信息
- **认证**: 是
- **权限**: 只有套餐所有者或管理员

### DELETE /api/packages/{package_id}
- **说明**: 删除套餐
- **认证**: 是
- **权限**: 只有套餐所有者或管理员

---

## Bookings 预约管理

### GET /api/bookings
- **说明**: 获取预约列表
- **认证**: 是
- **权限**: 根据角色返回不同的预约

### GET /api/bookings/my
- **说明**: 获取当前用户（客户）的预约列表
- **认证**: 是

### POST /api/bookings
- **说明**: 创建新预约
- **认证**: 是
- **请求体**:
```json
{
  "package_id": 1,
  "photographer_id": 2,
  "booking_time": "2026-05-20T14:00:00",
  "duration": 120,
  "shoot_type": "婚纱摄影",
  "notes": "希望可以拍一些外景",
  "total_amount": 599
}
```

### GET /api/bookings/{booking_id}
- **说明**: 获取单个预约详情
- **认证**: 是
- **权限**: 客户、摄影师或管理员

### PUT /api/bookings/{booking_id}
- **说明**: 更新预约（只能在 pending 状态下修改）
- **认证**: 是
- **权限**: 只有预约客户

### POST /api/bookings/{booking_id}/approve
- **说明**: 批准预约
- **认证**: 是
- **权限**: 摄影师、所有者或管理员

### POST /api/bookings/{booking_id}/reject
- **说明**: 拒绝预约
- **认证**: 是
- **权限**: 摄影师、所有者或管理员

### POST /api/bookings/{booking_id}/complete
- **说明**: 标记预约为已完成
- **认证**: 是
- **权限**: 摄影师、所有者或管理员

### POST /api/bookings/{booking_id}/cancel
- **说明**: 取消预约
- **认证**: 是
- **权限**: 客户、摄影师、所有者或管理员
