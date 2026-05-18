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
      <div class="filter-panel">
        <div class="filter-row">
          <span class="filter-label">人物</span>
          <div class="filter-options">
            <button 
              :class="['filter-btn', { active: filterFace === '' }]" 
              @click="filterFace = ''"
            >全部</button>
            <button 
              :class="['filter-btn', { active: filterFace === 'hasFace' }]" 
              @click="filterFace = 'hasFace'"
            >有</button>
            <button 
              :class="['filter-btn', { active: filterFace === 'noFace' }]" 
              @click="filterFace = 'noFace'"
            >无</button>
          </div>
        </div>
        <div class="filter-divider"></div>
        <div class="filter-row">
          <span class="filter-label">曝光</span>
          <div class="filter-options">
            <button 
              :class="['filter-btn', { active: filterExposure === '' }]" 
              @click="filterExposure = ''"
            >全部</button>
            <button 
              :class="['filter-btn', { active: filterExposure === 'bright' }]" 
              @click="filterExposure = 'bright'"
            >亮调</button>
            <button 
              :class="['filter-btn', { active: filterExposure === 'normal' }]" 
              @click="filterExposure = 'normal'"
            >正常</button>
            <button 
              :class="['filter-btn', { active: filterExposure === 'dark' }]" 
              @click="filterExposure = 'dark'"
            >暗调</button>
          </div>
        </div>
        <div class="filter-divider"></div>
        <div class="filter-row">
          <span class="filter-label">清晰度</span>
          <div class="filter-options">
            <button 
              :class="['filter-btn', { active: filterSharpness === '' }]" 
              @click="filterSharpness = ''"
            >全部</button>
            <button 
              :class="['filter-btn', { active: filterSharpness === 'clear' }]" 
              @click="filterSharpness = 'clear'"
            >清晰</button>
            <button 
              :class="['filter-btn', { active: filterSharpness === 'blurry' }]" 
              @click="filterSharpness = 'blurry'"
            >模糊</button>
          </div>
        </div>
      </div>
      <label class="upload-label" :class="{ disabled: isUploading }">
        <input ref="uploadInput" type="file" multiple accept="image/*" @change="handleFileUpload" :disabled="isUploading" />
        <span>{{ isUploading ? "上传中..." : "上传照片" }}</span>
      </label>
    </div>

    <div v-if="isUploading" class="upload-progress">
      <div class="progress-header">
        <span>正在上传: {{ uploadFileName }}</span>
        <span>{{ uploadProgress }}%</span>
      </div>
      <div class="progress-bar">
        <div class="progress-fill" :style="{ width: uploadProgress + '%' }"></div>
      </div>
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
        :class="{
          selected: selectedPhotos.includes(photo.id),
          'feedback-photo': showFeedbackMode && getPhotoFeedback(photo.id).length > 0,
        }"
        @click="handlePhotoCardClick(photo)"
      >
        <div class="photo-thumbnail">
          <img :src="photo.thumbnail_url" :alt="photo.filename" />
          <div class="badges-container">
            <div v-if="photo.has_face !== null" class="badge face">
              {{ photo.has_face ? '有人物' : (photo.content_category ? categoryText[photo.content_category] : '无人物') }}
            </div>
            <div v-if="photo.brightness_level" class="badge" :class="photo.brightness_level">{{ photo.brightness_level === 'bright' ? '亮调' : photo.brightness_level === 'dark' ? '暗调' : '正常' }}</div>
            <div v-if="photo.is_blurry !== null" class="badge" :class="photo.is_blurry ? 'blur' : 'clear'">{{ photo.is_blurry ? '模糊' : '清晰' }}</div>
          </div>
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
    <div v-if="showFeedbackModal" class="modal-overlay" @click.self="closeFeedbackModal">
      <div class="feedback-modal">
        <div class="feedback-modal-header">
          <h3>{{ feedbackPhoto?.filename }} - 反馈详情</h3>
          <button class="close-btn" @click="closeFeedbackModal">关闭</button>
        </div>
        <div class="feedback-modal-body">
          <div class="feedback-preview">
            <img :src="feedbackPhoto?.original_url || feedbackPhoto?.thumbnail_url" :alt="feedbackPhoto?.filename" />
          </div>
          <div class="feedback-list">
            <div v-if="feedbackEntries.length === 0" class="feedback-empty">暂无反馈</div>
            <div v-for="entry in feedbackEntries" :key="entry.id" class="feedback-entry">
              <div class="feedback-entry-header">
                <span class="feedback-visitor">{{ entry.visitor_name || "匿名访客" }}</span>
                <span class="feedback-key">{{ entry.key }}</span>
              </div>
              <div class="feedback-tags">
                <span v-if="entry.is_favorite" class="feedback-tag favorite">收藏</span>
                <span v-if="entry.is_retouch_candidate" class="feedback-tag retouch">精修</span>
                <span v-if="entry.is_rejected" class="feedback-tag rejected">拒绝</span>
                <span
                  v-if="!entry.is_favorite && !entry.is_retouch_candidate && !entry.is_rejected"
                  class="feedback-tag neutral"
                >
                  已查看
                </span>
              </div>
              <div v-if="entry.comment" class="feedback-comment">{{ entry.comment }}</div>
            </div>
          </div>
        </div>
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
const selectedPhotos = ref([]);
const showMoveModal = ref(false);
const moveAlbumId = ref("");
const showPreviewModal = ref(false);
const previewPhoto = ref(null);
const showFeedbackModal = ref(false);
const feedbackPhoto = ref(null);
const albumSelections = ref([]);
const uploadInput = ref(null);
const uploadProgress = ref(0);
const isUploading = ref(false);
const uploadFileName = ref("");

const filterFace = ref("");
const filterExposure = ref("");
const filterSharpness = ref("");
const showFeedbackMode = computed(() => route.query.showFeedback === "true");
const feedbackEntries = computed(() => {
  if (!feedbackPhoto.value) return [];
  return albumSelections.value.filter((entry) => entry.photo_id === feedbackPhoto.value.id);
});

const categoryText = {
  flower: "🌸 花朵",
  bird: "🐦 鸟类",
  rabbit: "🐰 兔子",
  dog: "🐕 狗狗",
  cat: "🐱 猫咪",
  animal: "🐾 动物",
  plant: "🌿 植物",
  tree: "🌳 树木",
  sky: "☁️ 天空",
};

const filteredPhotos = computed(() => {
  let result = photos.value;

  if (selectedAlbum.value) {
    result = result.filter((photo) => photo.album_id === Number(selectedAlbum.value));
  }

  if (filterFace.value === "hasFace") {
    result = result.filter((photo) => photo.has_face);
  } else if (filterFace.value === "noFace") {
    result = result.filter((photo) => !photo.has_face);
  }

  if (filterExposure.value) {
    result = result.filter((photo) => photo.brightness_level === filterExposure.value);
  }

  if (filterSharpness.value === "clear") {
    result = result.filter((photo) => !photo.is_blurry);
  } else if (filterSharpness.value === "blurry") {
    result = result.filter((photo) => photo.is_blurry);
  }

  return result;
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
    if (showFeedbackMode.value && selectedAlbum.value) {
      await loadAlbumSelections();
    } else {
      albumSelections.value = [];
    }
  } catch (error) {
    console.error("Failed to load photos:", error);
  }
};

const loadAlbumSelections = async () => {
  if (!selectedAlbum.value) {
    albumSelections.value = [];
    return;
  }

  try {
    const response = await albumsApi.getSelections(selectedAlbum.value);
    if (response.success) {
      albumSelections.value = response.data;
    } else {
      albumSelections.value = [];
    }
  } catch (error) {
    console.error("Failed to load album selections:", error);
    albumSelections.value = [];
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
  if (!showFeedbackMode.value) {
    albumSelections.value = [];
  }
};

const toggleSelect = (photoId) => {
  const index = selectedPhotos.value.indexOf(photoId);
  if (index === -1) {
    selectedPhotos.value.push(photoId);
  } else {
    selectedPhotos.value.splice(index, 1);
  }
};

const getPhotoFeedback = (photoId) => {
  return albumSelections.value.filter((entry) => entry.photo_id === photoId);
};

const openFeedbackModal = (photo) => {
  feedbackPhoto.value = photo;
  showFeedbackModal.value = true;
};

const closeFeedbackModal = () => {
  showFeedbackModal.value = false;
  feedbackPhoto.value = null;
};

const handlePhotoCardClick = (photo) => {
  if (showFeedbackMode.value) {
    openFeedbackModal(photo);
    return;
  }
  toggleSelect(photo.id);
};

const handleFileUpload = async (event) => {
  const files = Array.from(event.target.files || []);
  if (!files.length) return;
  if (!ensureSelectionsBeforeAction(true)) {
    event.target.value = "";
    return;
  }

  isUploading.value = true;

  try {
    for (const file of files) {
      uploadFileName.value = file.name;
      uploadProgress.value = 0;

      const formData = new FormData();
      formData.append("file", file);
      formData.append("album_id", selectedAlbum.value);
      
      await photosApi.upload(selectedProject.value, formData, (percent) => {
        uploadProgress.value = percent;
      });
    }

    await loadPhotos();
    alert(`成功上传 ${files.length} 张照片`);
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "上传失败");
  } finally {
    isUploading.value = false;
    uploadProgress.value = 0;
    uploadFileName.value = "";
    event.target.value = "";
  }
};

const triggerUpload = () => {
  if (!ensureSelectionsBeforeAction(true)) return;
  uploadInput.value?.click();
};

const viewOriginal = (photo) => {
  if (showFeedbackMode.value) {
    openFeedbackModal(photo);
    return;
  }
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

.filter-panel {
  background: #ffffff;
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  padding: 8px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 200px;
}

.filter-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.filter-label {
  font-size: 12px;
  color: #6b7280;
  width: 36px;
  flex-shrink: 0;
}

.filter-options {
  display: flex;
  gap: 4px;
}

.filter-btn {
  padding: 4px 10px;
  border: 1px solid #d1d5db;
  border-radius: 4px;
  background: #ffffff;
  font-size: 12px;
  color: #4b5563;
  cursor: pointer;
  transition: all 0.2s;
}

.filter-btn:hover {
  border-color: #1f5f8b;
  color: #1f5f8b;
}

.filter-btn.active {
  background: #1f5f8b;
  border-color: #1f5f8b;
  color: #ffffff;
}

.filter-divider {
  height: 1px;
  background: repeating-linear-gradient(
    to right,
    #d1d5db,
    #d1d5db 2px,
    transparent 2px,
    transparent 4px
  );
  margin: 4px 0;
}

.upload-label {
  background: #1f5f8b;
  color: #fff;
  padding: 10px 16px;
  border-radius: 8px;
  transition: all 0.2s;
}

.upload-label.disabled {
  background: #94a3b8;
  cursor: not-allowed;
}

.upload-progress {
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.progress-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 14px;
  color: #1f2a37;
}

.progress-bar {
  height: 8px;
  background: #e2e8f0;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #1f5f8b;
  border-radius: 4px;
  transition: width 0.3s ease;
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
.photo-card.feedback-photo {
  box-shadow: 0 0 0 3px #f59e0b;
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

.badges-container {
  position: absolute;
  top: 4px;
  right: 4px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.feedback-chip {
  position: absolute;
  left: 8px;
  bottom: 8px;
  background: rgba(15, 23, 42, 0.82);
  color: #fff;
  font-size: 11px;
  padding: 4px 8px;
  border-radius: 999px;
}

.badge {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 12px;
  color: #fff;
}

.badge.face {
  background: #1f5f8b;
}

.badge.clear {
  background: #16a34a;
}

.badge.blur {
  background: #dc2626;
}

.badge.normal {
  background: #16a34a;
}

.badge.dark {
  background: #4b5563;
}

.badge.bright {
  background: #ea580c;
}

.badge.flower {
  background: #ec4899;
}

.badge.bird {
  background: #8b5cf6;
}

.badge.rabbit {
  background: #f472b6;
}

.badge.animal {
  background: #06b6d4;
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
.feedback-modal {
  width: min(920px, 92vw);
  max-height: 88vh;
  overflow-y: auto;
  background: #fff;
  border-radius: 16px;
  padding: 20px;
}
.feedback-modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}
.feedback-modal-header h3 {
  margin: 0;
  color: #111827;
}
.feedback-modal-body {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(280px, 0.9fr);
  gap: 20px;
}
.feedback-preview {
  background: #f8fafc;
  border-radius: 12px;
  overflow: hidden;
}
.feedback-preview img {
  width: 100%;
  max-height: 70vh;
  object-fit: contain;
  display: block;
}
.feedback-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.feedback-empty {
  padding: 24px;
  background: #f8fafc;
  border-radius: 12px;
  color: #64748b;
  text-align: center;
}
.feedback-entry {
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 14px;
  background: #fff;
}
.feedback-entry-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.feedback-visitor {
  font-weight: 600;
  color: #111827;
}
.feedback-key {
  font-family: monospace;
  font-size: 12px;
  color: #64748b;
}
.feedback-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.feedback-tag {
  padding: 4px 8px;
  border-radius: 999px;
  font-size: 12px;
}
.feedback-tag.favorite {
  background: #fee2e2;
  color: #b42318;
}
.feedback-tag.retouch {
  background: #fef3c7;
  color: #b45309;
}
.feedback-tag.rejected {
  background: #e5e7eb;
  color: #475467;
}
.feedback-tag.neutral {
  background: #e0f2fe;
  color: #0369a1;
}
.feedback-comment {
  margin-top: 10px;
  color: #475467;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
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
@media (max-width: 900px) {
  .feedback-modal-body {
    grid-template-columns: 1fr;
  }
}
</style>
