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
        <div class="filter-divider"></div>
        <div class="filter-row">
          <span class="filter-label">反馈</span>
          <div class="filter-options">
            <button 
              :class="['filter-btn', { active: filterFeedback === '' }]" 
              @click="filterFeedback = ''"
            >全部</button>
            <button 
              :class="['filter-btn', { active: filterFeedback === 'favorite' }]" 
              @click="filterFeedback = 'favorite'"
            >收藏</button>
            <button 
              :class="['filter-btn', { active: filterFeedback === 'retouch' }]" 
              @click="filterFeedback = 'retouch'"
            >精修</button>
            <button 
              :class="['filter-btn', { active: filterFeedback === 'rejected' }]" 
              @click="filterFeedback = 'rejected'"
            >拒绝</button>
            <button 
              :class="['filter-btn', { active: filterFeedback === 'comment' }]" 
              @click="filterFeedback = 'comment'"
            >有评论</button>
          </div>
        </div>
      </div>
      
      <label class="upload-btn">
        <input type="file" multiple accept="image/*" @change="handleFileSelect" />
        <span>📤 上传照片</span>
      </label>
    </div>

    <div v-if="showFeedbackStats && feedbackSummary" class="feedback-stats">
      <div class="stat-item">
        <span class="stat-value">{{ feedbackSummary.total_photos }}</span>
        <span class="stat-label">总照片</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ feedbackSummary.selected_photos }}</span>
        <span class="stat-label">已操作</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ feedbackSummary.favorite_photos }}</span>
        <span class="stat-label">收藏</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ feedbackSummary.retouch_candidate_photos }}</span>
        <span class="stat-label">精修候选</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ feedbackSummary.rejected_photos }}</span>
        <span class="stat-label">拒绝</span>
      </div>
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
        :class="['photo-card', { 
          selected: selectedPhotos.includes(photo.id),
          'feedback-favorite': getSelection(photo.id)?.is_favorite,
          'feedback-retouch': getSelection(photo.id)?.is_retouch_candidate,
          'feedback-rejected': getSelection(photo.id)?.is_rejected,
          'feedback-comment': getSelection(photo.id)?.comment
        }]"
        @click="toggleSelect(photo.id)"
        @mouseenter="showTooltip(photo.id, $event)"
        @mouseleave="hideTooltip"
      >
        <div class="photo-wrapper">
          <img :src="photo.thumbnail_url" :alt="photo.filename" />
          <div class="badges-container">
            <div v-if="photo.has_face !== null" class="photo-badge" :class="photo.has_face ? 'face' : 'category'">{{ photo.has_face ? '有人物' : (photo.content_category || '无人物') }}</div>
            <div v-if="photo.brightness_level" class="photo-badge" :class="photo.brightness_level">{{ photo.brightness_level === 'bright' ? '亮调' : photo.brightness_level === 'dark' ? '暗调' : '正常' }}</div>
            <div v-if="photo.is_blurry !== null" class="photo-badge" :class="photo.is_blurry ? 'blur' : 'clear'">{{ photo.is_blurry ? '模糊' : '清晰' }}</div>
          </div>
          <div v-if="selectedPhotos.includes(photo.id)" class="selected-mark">✓</div>
          
          <div v-if="getSelection(photo.id)" class="feedback-badges">
            <span v-if="getSelection(photo.id).is_favorite" class="feedback-badge favorite" title="收藏">❤️</span>
            <span v-if="getSelection(photo.id).is_retouch_candidate" class="feedback-badge retouch" title="精修候选">✨</span>
            <span v-if="getSelection(photo.id).is_rejected" class="feedback-badge rejected" title="拒绝">❌</span>
            <span v-if="getSelection(photo.id).comment" class="feedback-badge comment" title="有评论">💬</span>
          </div>
        </div>
        <div class="photo-info">
          <span class="photo-name">{{ photo.filename }}</span>
        </div>
      </div>
    </div>

    <div v-if="tooltipVisible" class="tooltip" :style="tooltipStyle">
      <div class="tooltip-header">
        <span class="tooltip-title">{{ tooltipData.visitor_name || '匿名访客' }}</span>
        <span class="tooltip-time">{{ formatTime(tooltipData.updated_at) }}</span>
      </div>
      <div class="tooltip-status">
        <span v-if="tooltipData.is_favorite" class="status-item">❤️ 收藏</span>
        <span v-if="tooltipData.is_retouch_candidate" class="status-item">✨ 精修候选</span>
        <span v-if="tooltipData.is_rejected" class="status-item">❌ 拒绝</span>
      </div>
      <div v-if="tooltipData.comment" class="tooltip-comment">
        <span class="comment-label">评论：</span>
        <span class="comment-text">{{ tooltipData.comment }}</span>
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
import { ref, computed, onMounted, watch } from "vue";
import { useRoute } from "vue-router";
import { projectsApi } from "../api/projects";
import { albumsApi } from "../api/albums";
import { photosApi } from "../api/photos";

const route = useRoute();
const projects = ref([]);
const albums = ref([]);
const photos = ref([]);
const selections = ref([]);
const feedbackSummary = ref(null);
const selectedProject = ref("");
const selectedAlbum = ref("");
const selectedPhotos = ref([]);
const showMoveModal = ref(false);
const moveToAlbum = ref("");
const loading = ref(false);
const uploading = ref(false);
const uploadProgress = ref(0);
const showFeedbackStats = ref(false);

const tooltipVisible = ref(false);
const tooltipData = ref({});
const tooltipStyle = ref({});

const filterFace = ref("");
const filterExposure = ref("");
const filterSharpness = ref("");
const filterFeedback = ref("");

const filteredPhotos = computed(() => {
  let result = photos.value;
  if (selectedAlbum.value) {
    result = result.filter((p) => p.album_id === parseInt(selectedAlbum.value));
  }
  if (filterFace.value === "hasFace") {
    result = result.filter((p) => p.has_face);
  } else if (filterFace.value === "noFace") {
    result = result.filter((p) => !p.has_face);
  }
  if (filterExposure.value) {
    result = result.filter((p) => p.brightness_level === filterExposure.value);
  }
  if (filterSharpness.value === "clear") {
    result = result.filter((p) => !p.is_blurry);
  } else if (filterSharpness.value === "blurry") {
    result = result.filter((p) => p.is_blurry);
  }
  if (filterFeedback.value === "favorite") {
    result = result.filter((p) => getSelection(p.id)?.is_favorite);
  } else if (filterFeedback.value === "retouch") {
    result = result.filter((p) => getSelection(p.id)?.is_retouch_candidate);
  } else if (filterFeedback.value === "rejected") {
    result = result.filter((p) => getSelection(p.id)?.is_rejected);
  } else if (filterFeedback.value === "comment") {
    result = result.filter((p) => getSelection(p.id)?.comment);
  }
  return result;
});

function getSelection(photoId) {
  return selections.value.find((s) => s.photo_id === photoId);
}

async function loadSelections() {
  if (!selectedAlbum.value) return;
  try {
    const [selectionsResult, summaryResult] = await Promise.all([
      albumsApi.getSelections(selectedAlbum.value),
      albumsApi.getSelectionsSummary(selectedAlbum.value)
    ]);
    if (selectionsResult.success) {
      selections.value = selectionsResult.data;
    }
    if (summaryResult.success) {
      feedbackSummary.value = summaryResult.data;
    }
  } catch (err) {
    console.error("加载选片记录失败:", err);
  }
}

function showTooltip(photoId, event) {
  const selection = getSelection(photoId);
  if (!selection) return;
  
  tooltipData.value = selection;
  tooltipStyle.value = {
    left: event.clientX + 15 + 'px',
    top: event.clientY + 15 + 'px'
  };
  tooltipVisible.value = true;
}

function hideTooltip() {
  tooltipVisible.value = false;
}

function formatTime(dateString) {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleString('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}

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
  selections.value = [];
  feedbackSummary.value = null;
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
    await loadSelections();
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
  
  const urlParams = new URLSearchParams(window.location.search);
  if (urlParams.get('showFeedback') === 'true') {
    showFeedbackStats.value = true;
  }
});

watch(() => route.query.showFeedback, (newVal) => {
  showFeedbackStats.value = newVal === 'true';
});

watch(selectedAlbum, () => {
  if (selectedAlbum.value) {
    loadSelections();
  }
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
  align-items: flex-start;
}
.toolbar select {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}
.filter-panel {
  background: #ffffff;
  border: 1px solid #e5e7eb;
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
.photo-card.feedback-favorite {
  border-color: #ef4444;
}
.photo-card.feedback-retouch {
  border-color: #f59e0b;
}
.photo-card.feedback-rejected {
  border-color: #9ca3af;
}
.photo-card.feedback-comment {
  border-color: #3b82f6;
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
.badges-container {
  position: absolute;
  top: 4px;
  right: 4px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  max-width: calc(100% - 8px);
}
.photo-badge {
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 10px;
  font-weight: 600;
  white-space: nowrap;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.15);
  backdrop-filter: blur(4px);
}
.photo-badge.face {
  background: rgba(59, 130, 246, 0.95);
  color: #ffffff;
}
.photo-badge.category {
  background: rgba(168, 85, 247, 0.95);
  color: #ffffff;
}
.photo-badge.clear {
  background: rgba(34, 197, 94, 0.95);
  color: #ffffff;
}
.photo-badge.blur {
  background: rgba(239, 68, 68, 0.95);
  color: #ffffff;
}
.photo-badge.dark {
  background: rgba(75, 85, 99, 0.95);
  color: #ffffff;
}
.photo-badge.bright {
  background: rgba(245, 158, 11, 0.95);
  color: #ffffff;
}
.photo-badge.normal {
  background: rgba(34, 197, 94, 0.95);
  color: #ffffff;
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
.feedback-badges {
  position: absolute;
  bottom: 4px;
  right: 4px;
  display: flex;
  gap: 4px;
}
.feedback-badge {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.7);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  cursor: pointer;
}
.feedback-badge.favorite {
  background: rgba(239, 68, 68, 0.9);
}
.feedback-badge.retouch {
  background: rgba(245, 158, 11, 0.9);
}
.feedback-badge.rejected {
  background: rgba(156, 163, 175, 0.9);
}
.feedback-badge.comment {
  background: rgba(59, 130, 246, 0.9);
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

.feedback-stats {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: #f0fdf4;
  border-radius: 12px;
  border: 1px solid #bbf7d0;
}
.feedback-stats .stat-item {
  text-align: center;
  padding: 8px 16px;
  background: #fff;
  border-radius: 8px;
  min-width: 80px;
}
.feedback-stats .stat-value {
  display: block;
  font-size: 20px;
  font-weight: bold;
  color: #16a34a;
}
.feedback-stats .stat-label {
  display: block;
  font-size: 12px;
  color: #6b7280;
  margin-top: 4px;
}

.tooltip {
  position: fixed;
  background: #1f2937;
  color: #fff;
  padding: 12px 16px;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  z-index: 10000;
  max-width: 300px;
  pointer-events: none;
}
.tooltip-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid #374151;
}
.tooltip-title {
  font-weight: 600;
  font-size: 14px;
}
.tooltip-time {
  font-size: 11px;
  color: #9ca3af;
}
.tooltip-status {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}
.status-item {
  font-size: 12px;
  padding: 2px 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
}
.tooltip-comment {
  padding-top: 8px;
  border-top: 1px solid #374151;
}
.comment-label {
  font-size: 12px;
  color: #9ca3af;
}
.comment-text {
  font-size: 13px;
  color: #e5e7eb;
  word-break: break-all;
}
</style>
