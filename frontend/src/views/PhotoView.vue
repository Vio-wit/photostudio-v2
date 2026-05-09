<template>
  <div class="photo-view">
    <div class="toolbar">
      <select v-model="selectedProject" @change="onProjectChange">
        <option value="">选择项目</option>
        <option v-for="project in projects" :key="project.id" :value="String(project.id)">
          {{ project.name }}
        </option>
      </select>
      <select v-model="selectedAlbum" @change="onAlbumChange">
        <option value="">选择相册</option>
        <option v-for="album in albums" :key="album.id" :value="String(album.id)">
          {{ album.name }}
        </option>
      </select>
      <select v-model="filterType">
        <option value="">全部</option>
        <option value="clear">清晰</option>
        <option value="blurry">模糊</option>
        <option value="normal">正常曝光</option>
        <option value="dark">偏暗</option>
        <option value="bright">偏亮</option>
        <option value="failed">分析失败</option>
      </select>
      <label class="upload-label">
        <input ref="uploadInput" type="file" multiple accept="image/*" @change="handleFileUpload" />
        <span>上传照片</span>
      </label>
    </div>

    <div v-if="selectedPhotos.length > 0" class="batch-actions">
      <span>已选择 {{ selectedPhotos.length }} 张照片</span>
      <button class="btn-secondary" @click="showMoveModal = true">移动到相册</button>
      <button class="btn-danger" @click="batchDelete">批量删除</button>
    </div>

    <div v-if="!selectedProject" class="empty-state">
      <p>请先选择项目</p>
    </div>
    <div v-else-if="!selectedAlbum" class="empty-state">
      <p>请先选择相册</p>
    </div>
    <div v-else-if="filteredPhotos.length === 0" class="empty-state">
      <p>当前相册暂无照片</p>
      <button class="btn-primary" @click="triggerUpload">上传照片</button>
    </div>

    <div v-else class="photo-grid">
      <div
        v-for="photo in filteredPhotos"
        :key="photo.id"
        class="photo-card"
        :class="{ selected: selectedPhotos.includes(photo.id) }"
        @click="toggleSelect(photo.id)"
      >
        <div class="photo-thumbnail">
          <img :src="photo.thumbnail_url" :alt="photo.filename" />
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

    <div v-if="showMoveModal" class="modal-overlay" @click.self="showMoveModal = false">
      <div class="modal">
        <h3>移动到相册</h3>
        <select v-model="moveAlbumId">
          <option value="">选择目标相册</option>
          <option v-for="album in albums" :key="album.id" :value="String(album.id)">
            {{ album.name }}
          </option>
        </select>
        <div class="form-actions">
          <button class="btn-secondary" @click="showMoveModal = false">取消</button>
          <button class="btn-primary" @click="batchMove">移动</button>
        </div>
      </div>
    </div>

    <div v-if="showPreviewModal" class="modal-overlay" @click.self="showPreviewModal = false">
      <div class="preview-modal">
        <img :src="previewPhoto?.original_url" :alt="previewPhoto?.filename" />
        <button class="close-btn" @click="showPreviewModal = false">关闭</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { albumsApi } from "../api/albums";
import { photosApi } from "../api/photos";
import { projectsApi } from "../api/projects";

const route = useRoute();
const router = useRouter();

const projects = ref([]);
const albums = ref([]);
const photos = ref([]);
const selectedProject = ref("");
const selectedAlbum = ref("");
const filterType = ref("");
const selectedPhotos = ref([]);
const showMoveModal = ref(false);
const moveAlbumId = ref("");
const showPreviewModal = ref(false);
const previewPhoto = ref(null);
const uploadInput = ref(null);

const filteredPhotos = computed(() => {
  let result = photos.value;

  if (selectedAlbum.value) {
    result = result.filter((photo) => photo.album_id === Number(selectedAlbum.value));
  }

  switch (filterType.value) {
    case "clear":
      return result.filter((photo) => !photo.is_blurry);
    case "blurry":
      return result.filter((photo) => photo.is_blurry);
    case "normal":
      return result.filter((photo) => photo.brightness_level === "normal");
    case "dark":
      return result.filter((photo) => photo.brightness_level === "dark");
    case "bright":
      return result.filter((photo) => photo.brightness_level === "bright");
    case "failed":
      return result.filter((photo) => photo.analysis_status === "failed");
    default:
      return result;
  }
});

const formatSize = (bytes = 0) => {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
};

const ensureSelectionsBeforeAction = (requireAlbum = false) => {
  if (!selectedProject.value) {
    alert("请先选择项目");
    return false;
  }

  if (requireAlbum && !selectedAlbum.value) {
    alert("请先选择相册");
    return false;
  }

  return true;
};

const syncRouteQuery = (projectId = selectedProject.value, albumId = selectedAlbum.value) => {
  const query = {};
  if (projectId) query.project = String(projectId);
  if (albumId) query.album = String(albumId);
  router.replace({ query });
};

const applyRouteSelection = () => {
  const projectId = route.query.project ? String(route.query.project) : "";
  const albumId = route.query.album ? String(route.query.album) : "";

  if (projectId) {
    selectedProject.value = projectId;
  } else if (!selectedProject.value && projects.value.length > 0) {
    selectedProject.value = String(projects.value[0].id);
  }

  selectedAlbum.value = albumId;
};

const loadProjects = async () => {
  try {
    const response = await projectsApi.getAll();
    if (response.success) {
      projects.value = response.data;
      applyRouteSelection();
      await loadAlbums();
      await loadPhotos();
    }
  } catch (error) {
    console.error("Failed to load projects:", error);
  }
};

const loadAlbums = async () => {
  if (!selectedProject.value) {
    albums.value = [];
    selectedAlbum.value = "";
    return;
  }

  try {
    const response = await albumsApi.getByProject(selectedProject.value);
    if (response.success) {
      albums.value = response.data;

      if (selectedAlbum.value) {
        const exists = albums.value.some((album) => String(album.id) === selectedAlbum.value);
        if (!exists) {
          selectedAlbum.value = "";
        }
      }
    }
  } catch (error) {
    console.error("Failed to load albums:", error);
  }
};

const loadPhotos = async () => {
  if (!selectedProject.value) {
    photos.value = [];
    return;
  }

  try {
    const response = await photosApi.getByProject(selectedProject.value);
    if (response.success) {
      photos.value = response.data;
    }
  } catch (error) {
    console.error("Failed to load photos:", error);
  }
};

const onProjectChange = async () => {
  selectedAlbum.value = "";
  selectedPhotos.value = [];
  syncRouteQuery(selectedProject.value, "");
  await loadAlbums();
  await loadPhotos();
};

const onAlbumChange = () => {
  selectedPhotos.value = [];
  syncRouteQuery(selectedProject.value, selectedAlbum.value);
};

const toggleSelect = (photoId) => {
  const index = selectedPhotos.value.indexOf(photoId);
  if (index === -1) {
    selectedPhotos.value.push(photoId);
  } else {
    selectedPhotos.value.splice(index, 1);
  }
};

const handleFileUpload = async (event) => {
  const files = Array.from(event.target.files || []);
  if (!files.length) return;
  if (!ensureSelectionsBeforeAction(true)) {
    event.target.value = "";
    return;
  }

  try {
    for (const file of files) {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("album_id", selectedAlbum.value);
      await photosApi.upload(selectedProject.value, formData);
    }

    await loadPhotos();
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "上传失败");
  } finally {
    event.target.value = "";
  }
};

const triggerUpload = () => {
  if (!ensureSelectionsBeforeAction(true)) return;
  uploadInput.value?.click();
};

const viewOriginal = (photo) => {
  previewPhoto.value = photo;
  showPreviewModal.value = true;
};

const deletePhoto = async (id) => {
  if (!confirm("确定要删除这张照片吗？")) return;

  try {
    await photosApi.delete(id);
    photos.value = photos.value.filter((photo) => photo.id !== id);
    selectedPhotos.value = selectedPhotos.value.filter((photoId) => photoId !== id);
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "删除失败");
  }
};

const batchMove = async () => {
  if (!moveAlbumId.value) {
    alert("请选择目标相册");
    return;
  }

  try {
    await photosApi.batchMove(selectedPhotos.value, Number(moveAlbumId.value));
    photos.value = photos.value.map((photo) =>
      selectedPhotos.value.includes(photo.id)
        ? { ...photo, album_id: Number(moveAlbumId.value) }
        : photo
    );
    selectedPhotos.value = [];
    showMoveModal.value = false;
    moveAlbumId.value = "";
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "移动失败");
  }
};

const batchDelete = async () => {
  if (!selectedPhotos.value.length) return;
  if (!confirm(`确定要删除选中的 ${selectedPhotos.value.length} 张照片吗？`)) return;

  try {
    await photosApi.batchDelete(selectedPhotos.value);
    photos.value = photos.value.filter((photo) => !selectedPhotos.value.includes(photo.id));
    selectedPhotos.value = [];
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "删除失败");
  }
};

watch(
  () => route.query,
  async () => {
    applyRouteSelection();
    await loadAlbums();
    await loadPhotos();
  }
);

onMounted(() => {
  loadProjects();
});
</script>

<style scoped>
.photo-view {
  max-width: 1400px;
  margin: 0 auto;
}

.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.toolbar select {
  padding: 10px;
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  font-size: 14px;
}

.upload-label {
  background: #1f5f8b;
  color: #fff;
  padding: 10px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.upload-label input {
  display: none;
}

.batch-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding: 12px;
  background: #fff;
  border-radius: 8px;
}

.photo-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
}

.photo-card {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  cursor: pointer;
}

.photo-card.selected {
  box-shadow: 0 0 0 3px #1f5f8b;
}

.photo-thumbnail {
  position: relative;
  aspect-ratio: 1;
  overflow: hidden;
}

.photo-thumbnail img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.badge {
  position: absolute;
  top: 8px;
  right: 8px;
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 12px;
  color: #fff;
}

.badge.blur {
  background: #b42318;
}

.badge.dark {
  background: #1e3a5f;
}

.badge.bright {
  background: #b07a00;
}

.photo-info {
  padding: 12px;
}

.photo-name {
  font-size: 13px;
  color: #1f2a37;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.photo-size {
  font-size: 12px;
  color: #94a3b8;
  margin-top: 4px;
}

.photo-actions {
  display: flex;
  gap: 8px;
  padding: 0 12px 12px;
}

.btn-primary,
.btn-secondary,
.btn-danger,
.btn-icon {
  border: none;
  border-radius: 8px;
  cursor: pointer;
}

.btn-primary {
  background: #1f5f8b;
  color: #fff;
  padding: 10px 20px;
}

.btn-secondary {
  background: #f1f5f9;
  color: #1f2a37;
  padding: 8px 16px;
}

.btn-danger {
  background: #fee2e2;
  color: #b42318;
  padding: 8px 16px;
}

.btn-icon {
  background: #f1f5f9;
  padding: 8px 10px;
}

.empty-state {
  text-align: center;
  padding: 60px;
  background: #fff;
  border-radius: 12px;
  color: #5b6b7c;
}

.empty-state button {
  margin-top: 16px;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  width: 90%;
  max-width: 400px;
}

.modal h3 {
  margin: 0 0 20px 0;
}

.modal select {
  width: 100%;
  padding: 10px;
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  font-size: 14px;
  margin-bottom: 20px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.preview-modal {
  position: relative;
  max-width: 90vw;
  max-height: 90vh;
}

.preview-modal img {
  max-width: 100%;
  max-height: 90vh;
}

.close-btn {
  position: absolute;
  top: -40px;
  right: 0;
  background: rgba(0, 0, 0, 0.5);
  color: #fff;
  border: none;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
}
</style>
