<template>
  <div class="albums">
    <div class="toolbar">
      <select v-model="selectedProject" @change="loadAlbums">
        <option value="">选择项目</option>
        <option v-for="p in projects" :key="p.id" :value="p.id">
          {{ p.name }}
        </option>
      </select>
      <button v-if="selectedProject" class="btn-primary" @click="showCreateModal = true">
        + 创建相册
      </button>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="!selectedProject" class="empty">
      <p>请先选择一个项目</p>
    </div>
    <div v-else-if="albums.length === 0" class="empty">
      <p>该项目暂无相册</p>
    </div>

    <div v-else class="albums-grid">
      <div v-for="album in albums" :key="album.id" class="album-card">
        <div class="album-header">
          <h3>{{ album.name }}</h3>
          <span :class="['badge', album.type]">{{ formatType(album.type) }}</span>
        </div>
        <div class="album-meta">
          <span>照片数: {{ album.photo_count || 0 }}</span>
          <span>{{ album.created_at }}</span>
        </div>
        <div class="album-actions">
          <button class="btn-secondary" @click="viewPhotos(album)">查看照片</button>
          <button class="btn-secondary" @click="manageKeys(album)">管理密钥</button>
          <button class="btn-secondary" @click="editAlbum(album)">编辑</button>
          <button class="btn-danger" @click="deleteAlbum(album.id)">删除</button>
        </div>
      </div>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <h3>{{ editingAlbum ? '编辑相册' : '创建相册' }}</h3>
        <form @submit.prevent="saveAlbum">
          <label>
            相册名称
            <input v-model="form.name" type="text" required />
          </label>
          <label>
            相册类型
            <select v-model="form.type">
              <option value="original">原图</option>
              <option value="selected">精选</option>
              <option value="retouched">精修</option>
              <option value="custom">自定义</option>
            </select>
          </label>
          <div class="modal-actions">
            <button type="button" class="btn-secondary" @click="closeModal">取消</button>
            <button type="submit" class="btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="showKeysModal" class="modal-overlay" @click="closeKeysModal">
      <div class="modal-content keys-modal" @click.stop>
        <h3>密钥管理 - {{ currentAlbum?.name }}</h3>
        <button class="btn-primary" @click="createKey">+ 生成密钥</button>
        <div v-if="keys.length === 0" class="empty">暂无密钥</div>
        <div v-else class="keys-list">
          <div v-for="key in keys" :key="key.id" class="key-item">
            <div class="key-info">
              <div class="key-value">{{ key.key }}</div>
              <div class="key-url">{{ getAccessUrl(key.key) }}</div>
            </div>
            <div class="key-status">
              <span :class="['badge', key.is_active ? 'active' : 'disabled']">
                {{ key.is_active ? '启用' : '停用' }}
              </span>
            </div>
            <div class="key-actions">
              <button
                v-if="key.is_active"
                class="btn-danger"
                @click="disableKey(key.id)"
              >停用</button>
              <button class="btn-secondary" @click="resetKey(key.id)">重置</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { projectsApi } from "../api/projects";
import { albumsApi } from "../api/albums";

const projects = ref([]);
const albums = ref([]);
const keys = ref([]);
const selectedProject = ref("");
const currentAlbum = ref(null);
const loading = ref(false);
const showCreateModal = ref(false);
const showKeysModal = ref(false);
const editingAlbum = ref(null);

const form = ref({
  name: "",
  type: "custom",
});

function formatType(type) {
  const types = {
    original: "原图",
    selected: "精选",
    retouched: "精修",
    custom: "自定义",
  };
  return types[type] || type;
}

function getAccessUrl(key) {
  return `http://localhost:5173/customer/gallery/${key}`;
}

async function loadProjects() {
  try {
    const result = await projectsApi.getProjects();
    if (result.success) {
      projects.value = result.data.filter((p) => p.access_type === "owner");
      const urlParams = new URLSearchParams(window.location.search);
      const projectParam = urlParams.get("project");
      if (projectParam && projects.value.some(p => p.id.toString() === projectParam)) {
        selectedProject.value = projectParam;
      } else if (projects.value.length > 0) {
        selectedProject.value = projects.value[0].id.toString();
      }
      if (selectedProject.value) {
        loadAlbums();
      }
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载项目失败");
  }
}

async function loadAlbums() {
  if (!selectedProject.value) return;
  loading.value = true;
  try {
    const result = await albumsApi.getAlbums(selectedProject.value);
    if (result.success) {
      albums.value = result.data;
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载相册失败");
  } finally {
    loading.value = false;
  }
}

function editAlbum(album) {
  editingAlbum.value = album;
  form.value = {
    name: album.name,
    type: album.type,
  };
  showCreateModal.value = true;
}

async function saveAlbum() {
  try {
    let result;
    if (editingAlbum.value) {
      result = await albumsApi.updateAlbum(editingAlbum.value.id, form.value);
    } else {
      result = await albumsApi.createAlbum(selectedProject.value, form.value);
    }
    if (result.success) {
      closeModal();
      loadAlbums();
    } else {
      alert(result.detail || "保存失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "保存失败");
  }
}

async function deleteAlbum(id) {
  if (!confirm("确定要删除这个相册吗？")) return;
  try {
    const result = await albumsApi.deleteAlbum(id);
    if (result.success) {
      loadAlbums();
    } else {
      alert(result.detail || "删除失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "删除失败");
  }
}

function viewPhotos(album) {
  window.location.href = `/admin/photos?project=${selectedProject.value}&album=${album.id}`;
}

function closeModal() {
  showCreateModal.value = false;
  editingAlbum.value = null;
  form.value = { name: "", type: "custom" };
}

async function manageKeys(album) {
  currentAlbum.value = album;
  try {
    const result = await albumsApi.getAlbumKeys(album.id);
    if (result.success) {
      keys.value = result.data;
    }
    showKeysModal.value = true;
  } catch (err) {
    alert(err.response?.data?.detail || "加载密钥失败");
  }
}

async function createKey() {
  try {
    const result = await albumsApi.createAlbumKey(currentAlbum.value.id, {
      allow_download: true,
      allow_selection: true,
      allow_comment: true,
      expires_at: null,
    });
    if (result.success) {
      keys.value.push(result.data);
    } else {
      alert(result.detail || "生成密钥失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "生成密钥失败");
  }
}

async function disableKey(keyId) {
  try {
    const result = await albumsApi.disableAlbumKey(keyId);
    if (result.success) {
      const key = keys.value.find((k) => k.id === keyId);
      if (key) key.is_active = false;
    } else {
      alert(result.detail || "停用失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "停用失败");
  }
}

async function resetKey(keyId) {
  try {
    const result = await albumsApi.resetAlbumKey(keyId);
    if (result.success) {
      const index = keys.value.findIndex((k) => k.id === keyId);
      if (index >= 0) {
        keys.value[index] = result.data;
      }
    } else {
      alert(result.detail || "重置失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "重置失败");
  }
}

function closeKeysModal() {
  showKeysModal.value = false;
  currentAlbum.value = null;
  keys.value = [];
}

onMounted(() => {
  loadProjects();
});
</script>

<style scoped>
.albums {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.toolbar {
  display: flex;
  gap: 12px;
}
.toolbar select {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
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
.loading,
.empty {
  padding: 48px;
  text-align: center;
  background: #fff;
  border-radius: 12px;
  color: #6b7280;
}
.albums-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}
.album-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}
.album-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.album-header h3 {
  margin: 0;
  font-size: 16px;
}
.badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.badge.original {
  background: #dbeafe;
  color: #1d4ed8;
}
.badge.selected {
  background: #dcfce7;
  color: #16a34a;
}
.badge.retouched {
  background: #fce7f3;
  color: #be185d;
}
.badge.custom {
  background: #e5e7eb;
  color: #4b5563;
}
.badge.active {
  background: #dcfce7;
  color: #16a34a;
}
.badge.disabled {
  background: #fee2e2;
  color: #dc2626;
}
.album-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
  font-size: 12px;
  color: #9ca3af;
}
.album-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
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
.modal-content.keys-modal {
  width: 600px;
  max-height: 80vh;
  overflow-y: auto;
}
.modal-content h3 {
  margin: 0 0 16px;
}
.modal-content label {
  display: block;
  margin-bottom: 12px;
}
.modal-content input,
.modal-content select {
  width: 100%;
  padding: 8px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  margin-top: 4px;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}
.keys-list {
  margin-top: 16px;
}
.key-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f9fafb;
  border-radius: 8px;
  margin-bottom: 8px;
}
.key-info {
  flex: 1;
}
.key-value {
  font-family: monospace;
  font-weight: bold;
  color: #1f2937;
}
.key-url {
  font-size: 12px;
  color: #6b7280;
  word-break: break-all;
}
.key-status {
  flex-shrink: 0;
}
.key-actions {
  flex-shrink: 0;
  display: flex;
  gap: 8px;
}
</style>
