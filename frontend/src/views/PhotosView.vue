<template>
  <div class="photos">
    <div class="toolbar">
      <select v-model="selectedProject" @change="handleProjectChange">
        <option value="">选择项目</option>
        <option v-for="p in projects" :key="p.id" :value="p.id">
          {{ p.name }}
        </option>
      </select>
      <select v-model="selectedAlbum" @change="loadPhotos">
        <option value="">全部相册</option>
        <option v-for="a in albums" :key="a.id" :value="a.id">
          {{ a.name }}
        </option>
      </select>
      <select v-model="filterType">
        <option value="">全部</option>
        <option value="clear">清晰</option>
        <option value="blurry">模糊</option>
        <option value="normal">正常曝光</option>
        <option value="dark">偏暗</option>
        <option value="bright">偏亮</option>
      </select>
      <label class="upload-btn">
        <input type="file" multiple accept="image/*" @change="handleFileSelect" />
        <span>📤 上传照片</span>
      </label>
    </div>

    <div v-if="selectedProject && selectedPhotos.length > 0" class="batch-actions">
      <span>已选择 {{ selectedPhotos.length }} 张照片</span>
      <button class="btn-secondary" @click="showMoveModal = true">移动到相册</button>
      <button class="btn-danger" @click="batchDelete">批量删除</button>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="!selectedProject" class="empty">
      <p>请先选择一个项目</p>
    </div>
    <div v-else-if="filteredPhotos.length === 0" class="empty">
      <p>该相册暂无照片</p>
    </div>

    <div v-else class="photos-grid">
      <div
        v-for="photo in filteredPhotos"
        :key="photo.id"
        :class="['photo-card', { selected: selectedPhotos.includes(photo.id) }]"
        @click="toggleSelect(photo.id)"
      >
        <div class="photo-wrapper">
          <img :src="photo.thumbnail_url" :alt="photo.filename" />
          <div v-if="photo.is_blurry" class="photo-badge blur">模糊</div>
          <div v-if="photo.brightness_level === 'dark'" class="photo-badge dark">偏暗</div>
          <div v-if="photo.brightness_level === 'bright'" class="photo-badge bright">偏亮</div>
          <div v-if="selectedPhotos.includes(photo.id)" class="selected-mark">✓</div>
        </div>
        <div class="photo-info">
          <span class="photo-name">{{ photo.filename }}</span>
        </div>
      </div>
    </div>

    <div v-if="showMoveModal" class="modal-overlay" @click="showMoveModal = false">
      <div class="modal-content" @click.stop>
        <h3>移动照片到相册</h3>
        <select v-model="moveToAlbum">
          <option value="">选择目标相册</option>
          <option v-for="a in albums" :key="a.id" :value="a.id">
            {{ a.name }}
          </option>
        </select>
        <div class="modal-actions">
          <button class="btn-secondary" @click="showMoveModal = false">取消</button>
          <button class="btn-primary" @click="doMove">确认移动</button>
        </div>
      </div>
    </div>

    <div v-if="uploading" class="upload-overlay">
      <div class="upload-progress">
        <p>上传中... {{ uploadProgress }}%</p>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: uploadProgress + '%' }"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { projectsApi } from "../api/projects";
import { albumsApi } from "../api/albums";
import { photosApi } from "../api/photos";

const projects = ref([]);
const albums = ref([]);
const photos = ref([]);
const selectedProject = ref("");
const selectedAlbum = ref("");
const filterType = ref("");
const selectedPhotos = ref([]);
const showMoveModal = ref(false);
const moveToAlbum = ref("");
const loading = ref(false);
const uploading = ref(false);
const uploadProgress = ref(0);

const filteredPhotos = computed(() => {
  let result = photos.value;
  if (selectedAlbum.value) {
    result = result.filter((p) => p.album_id === parseInt(selectedAlbum.value));
  }
  switch (filterType.value) {
    case "clear":
      return result.filter((p) => !p.is_blurry);
    case "blurry":
      return result.filter((p) => p.is_blurry);
    case "normal":
      return result.filter((p) => p.brightness_level === "normal");
    case "dark":
      return result.filter((p) => p.brightness_level === "dark");
    case "bright":
      return result.filter((p) => p.brightness_level === "bright");
    default:
      return result;
  }
});

async function loadProjects() {
  try {
    const result = await projectsApi.getProjects();
    if (result.success) {
      projects.value = result.data;
      const urlParams = new URLSearchParams(window.location.search);
      const projectParam = urlParams.get("project");
      const albumParam = urlParams.get("album");
      
      if (projectParam && projects.value.some(p => p.id.toString() === projectParam)) {
        selectedProject.value = projectParam;
      } else if (projects.value.length > 0) {
        selectedProject.value = projects.value[0].id.toString();
      }
      
      if (selectedProject.value) {
        await handleProjectChange();
        
        if (albumParam) {
          selectedAlbum.value = albumParam;
          await loadPhotos();
        }
      }
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载项目失败");
  }
}

async function handleProjectChange() {
  if (!selectedProject.value) return;
  selectedAlbum.value = "";
  selectedPhotos.value = [];
  await loadAlbums();
  await loadPhotos();
}

async function loadAlbums() {
  try {
    const result = await albumsApi.getAlbums(selectedProject.value);
    if (result.success) {
      albums.value = result.data;
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载相册失败");
  }
}

async function loadPhotos() {
  loading.value = true;
  try {
    const albumId = selectedAlbum.value ? selectedAlbum.value : null;
    const result = await photosApi.getByProject(selectedProject.value, albumId);
    if (result.success) {
      photos.value = result.data;
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载照片失败");
  } finally {
    loading.value = false;
  }
}

function toggleSelect(photoId) {
  const index = selectedPhotos.value.indexOf(photoId);
  if (index >= 0) {
    selectedPhotos.value.splice(index, 1);
  } else {
    selectedPhotos.value.push(photoId);
  }
}

async function handleFileSelect(event) {
  const files = Array.from(event.target.files);
  if (files.length === 0) return;

  if (!selectedProject.value) {
    alert("请先选择项目");
    return;
  }

  if (!selectedAlbum.value) {
    alert("请先选择相册");
    return;
  }

  uploading.value = true;
  uploadProgress.value = 0;

  for (let i = 0; i < files.length; i++) {
    const file = files[i];
    const formData = new FormData();
    formData.append("file", file);
    if (selectedAlbum.value) {
      formData.append("album_id", selectedAlbum.value);
    }

    try {
      await photosApi.upload(selectedProject.value, formData);
    } catch (err) {
      console.error("上传失败:", err);
    }

    uploadProgress.value = Math.round(((i + 1) / files.length) * 100);
  }

  uploading.value = false;
  await loadPhotos();
  event.target.value = "";
}

async function doMove() {
  if (selectedPhotos.value.length === 0) {
    alert("请先选择要移动的照片");
    return;
  }
  if (!moveToAlbum.value) {
    alert("请选择目标相册");
    return;
  }
  try {
    const result = await photosApi.batchMove(selectedPhotos.value, parseInt(moveToAlbum.value));
    if (result.success) {
      if (result.data.moved_count === 0) {
        alert("没有照片被移动，可能是权限不足");
      } else {
        alert(`成功移动 ${result.data.moved_count} 张照片`);
      }
      showMoveModal.value = false;
      selectedPhotos.value = [];
      moveToAlbum.value = "";
      await loadPhotos();
    } else {
      alert(result.detail || "移动失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "移动失败");
  }
}

async function batchDelete() {
  if (selectedPhotos.value.length === 0) {
    alert("请先选择要删除的照片");
    return;
  }
  if (!confirm(`确定要删除选中的 ${selectedPhotos.value.length} 张照片吗？`)) return;
  try {
    const result = await photosApi.batchDelete(selectedPhotos.value);
    if (result.success) {
      if (result.data.deleted_count === 0) {
        alert("没有照片被删除，可能是权限不足");
      } else {
        alert(`成功删除 ${result.data.deleted_count} 张照片`);
      }
      selectedPhotos.value = [];
      await loadPhotos();
    } else {
      alert(result.detail || "删除失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "删除失败");
  }
}

onMounted(() => {
  loadProjects();
});
</script>

<style scoped>
.photos {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.toolbar {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}
.toolbar select {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}
.upload-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: #1f5f8b;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.upload-btn input {
  display: none;
}
.btn-primary {
  background: #1f5f8b;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.btn-secondary {
  background: #e5e7eb;
  color: #374151;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.btn-danger {
  background: #dc2626;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.batch-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #fff;
  border-radius: 8px;
}
.loading,
.empty {
  padding: 48px;
  text-align: center;
  background: #fff;
  border-radius: 12px;
  color: #6b7280;
}
.photos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 12px;
}
.photo-card {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  border: 2px solid transparent;
  transition: border-color 0.2s;
}
.photo-card.selected {
  border-color: #1f5f8b;
}
.photo-wrapper {
  position: relative;
  aspect-ratio: 1;
  background: #f9fafb;
}
.photo-wrapper img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.photo-badge {
  position: absolute;
  top: 4px;
  left: 4px;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 500;
}
.photo-badge.blur {
  background: #fee2e2;
  color: #dc2626;
}
.photo-badge.dark {
  background: #d1d5db;
  color: #1f2937;
}
.photo-badge.bright {
  background: #fef3c7;
  color: #b45309;
}
.selected-mark {
  position: absolute;
  top: 4px;
  right: 4px;
  width: 20px;
  height: 20px;
  background: #1f5f8b;
  color: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}
.photo-info {
  padding: 8px;
}
.photo-name {
  font-size: 12px;
  color: #6b7280;
  display: block;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
}
.modal-content {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  width: 400px;
}
.modal-content h3 {
  margin: 0 0 16px;
}
.modal-content select {
  width: 100%;
  padding: 8px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  margin-bottom: 16px;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
.upload-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}
.upload-progress {
  background: #fff;
  padding: 32px;
  border-radius: 12px;
  text-align: center;
}
.progress-bar {
  width: 300px;
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  margin-top: 16px;
  overflow: hidden;
}
.progress-fill {
  height: 100%;
  background: #1f5f8b;
  transition: width 0.3s;
}
</style>
