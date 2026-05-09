<template>
  <main class="gallery-page">
    <header class="header">
      <div class="header-left">
        <button class="back-btn" @click="goBack">← 返回</button>
        <h1>
          {{ album?.album_name || "相册" }}
        </h1>
      </div>

      <!-- 统计信息 -->
      <div v-if="summary" class="stats">
        <div class="stat-item">
          <span class="stat-label">总照片</span>
          <span class="stat-value">{{ summary.total_photos }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">已操作</span>
          <span class="stat-value">{{ summary.selected_photos }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">收藏</span>
          <span class="stat-value">{{ summary.favorite_photos }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">拒绝</span>
          <span class="stat-value">{{ summary.rejected_photos }}</span>
        </div>
      </div>
    </header>

    <!-- 访问者姓名输入 -->
    <div class="visitor-section">
      <label>
        您的姓名（可选）
        <input
          v-model="galleryStore.visitorName"
          type="text"
          placeholder="请输入您的姓名"
        />
      </label>
    </div>

    <!-- 加载中 -->
    <div v-if="galleryStore.loading" class="loading">
      <p>加载中...</p>
    </div>

    <!-- 错误信息 -->
    <div v-else-if="galleryStore.error" class="error">
      <p>{{ galleryStore.error }}</p>
      <button class="retry-btn" @click="retryLoad">重试</button>
    </div>

    <!-- 照片网格 -->
    <div v-else class="photos-grid">
      <div v-for="photo in photos" :key="photo.id" class="photo-card">
        <div class="photo-wrapper">
          <img
            :src="photo.thumbnail_url"
            :alt="photo.filename"
            @click="openPhotoDetail(photo)"
          />

          <!-- 选片操作按钮 -->
          <div class="photo-actions">
            <button
              class="action-btn favorite"
              :class="{ active: isFavorite(photo.id) }"
              @click.stop="toggleFavorite(photo.id)"
              title="收藏"
            >
              ❤️
            </button>
            <button
              class="action-btn retouch"
              :class="{ active: isRetouchCandidate(photo.id) }"
              @click.stop="toggleRetouchCandidate(photo.id)"
              title="精修候选"
            >
              ✨
            </button>
            <button
              class="action-btn reject"
              :class="{ active: isRejected(photo.id) }"
              @click.stop="toggleRejected(photo.id)"
              title="拒绝"
            >
              ❌
            </button>
          </div>
        </div>

        <div class="photo-info">
          <span class="photo-name">{{ photo.filename }}</span>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="photos.length === 0 && !galleryStore.loading" class="empty-state">
        <p>暂无照片</p>
      </div>
    </div>

    <!-- 照片详情模态框 -->
    <div v-if="selectedPhoto" class="modal-overlay" @click="closePhotoDetail">
      <div class="modal-content" @click.stop>
        <button class="modal-close" @click="closePhotoDetail">×</button>
        <img :src="selectedPhoto.original_url" :alt="selectedPhoto.filename" />
        <div class="modal-info">
          <h3>{{ selectedPhoto.filename }}</h3>
        </div>
      </div>
    </div>
  </main>
</template>

<script setup>
import { onMounted, onUnmounted, computed } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useGalleryStore } from "../stores/gallery";

const router = useRouter();
const route = useRoute();
const galleryStore = useGalleryStore();

const selectedPhoto = computed(() => null); // 暂时不实现详情模态框的响应式

const photos = computed(() => galleryStore.photos);
const album = computed(() => galleryStore.album);
const summary = computed(() => galleryStore.summary);

function isFavorite(photoId) {
  const selection = galleryStore.getSelectionForPhoto(photoId);
  return selection?.is_favorite;
}

function isRetouchCandidate(photoId) {
  const selection = galleryStore.getSelectionForPhoto(photoId);
  return selection?.is_retouch_candidate;
}

function isRejected(photoId) {
  const selection = galleryStore.getSelectionForPhoto(photoId);
  return selection?.is_rejected;
}

async function toggleFavorite(photoId) {
  const currentSelection = galleryStore.getSelectionForPhoto(photoId);
  await galleryStore.saveSelection(photoId, {
    is_favorite: !currentSelection?.is_favorite,
  });
}

async function toggleRetouchCandidate(photoId) {
  const currentSelection = galleryStore.getSelectionForPhoto(photoId);
  await galleryStore.saveSelection(photoId, {
    is_retouch_candidate: !currentSelection?.is_retouch_candidate,
  });
}

async function toggleRejected(photoId) {
  const currentSelection = galleryStore.getSelectionForPhoto(photoId);
  await galleryStore.saveSelection(photoId, {
    is_rejected: !currentSelection?.is_rejected,
  });
}

function goBack() {
  router.push("/login");
}

function retryLoad() {
  const key = route.params.key;
  if (key) {
    galleryStore.loadAlbum(key);
  }
}

function openPhotoDetail(photo) {
  // 可以在这里实现查看大图的功能
  window.open(photo.original_url, "_blank");
}

function closePhotoDetail() {
  // 关闭详情模态框
}

onMounted(() => {
  const key = route.params.key;
  if (key) {
    galleryStore.loadAlbum(key);
  }
});

onUnmounted(() => {
  galleryStore.clearGallery();
});
</script>

<style scoped>
* {
  box-sizing: border-box;
}
.gallery-page {
  min-height: 100vh;
  background: #f3f4f6;
  font-family: "Segoe UI", sans-serif;
}
.header {
  background: #ffffff;
  padding: 16px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}
.back-btn {
  background: #e5e7eb;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
  font-size: 14px;
  color: #374151;
}
.back-btn:hover {
  background: #d1d5db;
}
.header h1 {
  margin: 0;
  font-size: 22px;
  color: #1f2937;
}
.stats {
  display: flex;
  gap: 24px;
}
.stat-item {
  text-align: center;
}
.stat-label {
  display: block;
  font-size: 12px;
  color: #6b7280;
}
.stat-value {
  display: block;
  font-size: 20px;
  font-weight: bold;
  color: #1f5f8b;
}
.visitor-section {
  padding: 16px 24px;
  background: #ffffff;
  margin-bottom: 16px;
}
.visitor-section label {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  color: #374151;
}
.visitor-section input {
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 14px;
  outline: none;
}
.visitor-section input:focus {
  border-color: #1f5f8b;
}
.loading,
.error {
  padding: 48px 24px;
  text-align: center;
  color: #6b7280;
}
.error {
  color: #b91c1c;
}
.retry-btn {
  margin-top: 16px;
  background: #1f5f8b;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.photos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
  padding: 16px 24px;
}
.photo-card {
  background: #ffffff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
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
  cursor: pointer;
}
.photo-actions {
  position: absolute;
  bottom: 8px;
  right: 8px;
  display: flex;
  gap: 6px;
}
.action-btn {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.9);
  cursor: pointer;
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0.8;
  transition: all 0.2s;
}
.action-btn:hover {
  opacity: 1;
  transform: scale(1.1);
}
.action-btn.active {
  background: #1f5f8b;
  color: #fff;
}
.photo-info {
  padding: 10px;
}
.photo-name {
  font-size: 13px;
  color: #4b5563;
  display: block;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 48px;
  color: #6b7280;
}
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}
.modal-content {
  max-width: 90vw;
  max-height: 90vh;
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  position: relative;
}
.modal-close {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 50%;
  background: #1f2937;
  color: #fff;
  font-size: 18px;
  cursor: pointer;
  z-index: 1001;
}
.modal-content img {
  max-width: 100%;
  max-height: calc(90vh - 60px);
  object-fit: contain;
}
.modal-info {
  padding: 12px 16px;
}
.modal-info h3 {
  margin: 0;
  font-size: 16px;
  color: #1f2937;
}
</style>
