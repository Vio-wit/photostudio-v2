<template>
  <div class="album-view">
    <div class="toolbar">
      <select v-model="selectedProject" @change="onProjectChange">
        <option value="">选择项目</option>
        <option v-for="project in projects" :key="project.id" :value="String(project.id)">
          {{ project.name }}
        </option>
      </select>
      <button class="btn-primary" @click="openCreateModal">创建相册</button>
    </div>

    <div v-if="!selectedProject" class="empty-state">
      <p>请先选择项目</p>
    </div>
    <div v-else-if="albums.length === 0" class="empty-state">
      <p>当前项目暂无相册</p>
      <button class="btn-primary" @click="openCreateModal">创建相册</button>
    </div>

    <div v-else class="album-grid">
      <div v-for="album in albums" :key="album.id" class="album-card">
        <div class="album-header">
          <h3>{{ album.name }}</h3>
          <span :class="['type-badge', album.type]">{{ typeText[album.type] }}</span>
        </div>
        <div class="album-meta">
          <span>{{ album.photo_count }} 张照片</span>
          <span>{{ album.key_count }} 个密钥</span>
        </div>
        <div class="album-actions">
          <button class="btn-secondary" @click="viewPhotos(album)">查看照片</button>
          <button class="btn-secondary" @click="manageKeys(album)">管理密钥</button>
          <button v-if="album.access_type === 'owner'" class="btn-secondary" @click="editAlbum(album)">编辑</button>
          <button v-if="album.access_type === 'owner'" class="btn-danger" @click="deleteAlbum(album.id)">删除</button>
        </div>
      </div>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal">
        <h3>{{ editingAlbum ? "编辑相册" : "创建相册" }}</h3>
        <div v-if="selectedProjectName" class="project-hint">
          当前项目：{{ selectedProjectName }}
        </div>
        <form @submit.prevent="saveAlbum">
          <div class="form-group">
            <label>相册名称</label>
            <input v-model.trim="form.name" type="text" required placeholder="请输入相册名称" />
          </div>
          <div class="form-group">
            <label>相册类型</label>
            <select v-model="form.type">
              <option value="original">原图</option>
              <option value="selected">精选</option>
              <option value="retouched">精修</option>
              <option value="custom">自定义</option>
            </select>
          </div>
          <div class="form-actions">
            <button type="button" class="btn-secondary" @click="closeModal">取消</button>
            <button type="submit" class="btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="showKeyModal" class="modal-overlay" @click.self="showKeyModal = false">
      <div class="modal keys-modal">
        <div class="modal-header">
          <h3>管理相册密钥 - {{ currentAlbum?.name }}</h3>
          <button class="btn-primary" @click="generateKey">生成新密钥</button>
        </div>
        <div v-if="albumKeys.length === 0" class="empty-state compact">
          <p>暂无密钥，请点击上方按钮生成</p>
        </div>
        <div v-else class="key-list">
          <div v-for="key in albumKeys" :key="key.id" class="key-item">
            <div class="key-info">
              <div class="key-code">{{ key.key }}</div>
              <div class="key-url">{{ key.access_url }}</div>
            </div>
            <div class="key-status">
              <span :class="['status', key.is_active ? 'active' : 'inactive']">
                {{ key.is_active ? "已启用" : "已停用" }}
              </span>
            </div>
            <div class="key-actions">
              <button v-if="key.is_active" class="btn-secondary" @click="disableKey(key.id)">停用</button>
              <button class="btn-secondary" @click="resetKey(key.id)">重置</button>
              <button class="btn-secondary" @click="copyUrl(key.access_url)">复制链接</button>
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
import { projectsApi } from "../api/projects";

const route = useRoute();
const router = useRouter();

const projects = ref([]);
const albums = ref([]);
const selectedProject = ref("");
const selectedAlbum = ref("");
const showCreateModal = ref(false);
const editingAlbum = ref(null);
const showKeyModal = ref(false);
const currentAlbum = ref(null);
const albumKeys = ref([]);

const form = ref({
  name: "",
  type: "custom",
});

const typeText = {
  original: "原图",
  selected: "精选",
  retouched: "精修",
  custom: "自定义",
};

const selectedProjectName = computed(() => {
  return projects.value.find((project) => String(project.id) === selectedProject.value)?.name || "";
});

const syncProjectQuery = () => {
  const query = {};
  if (selectedProject.value) {
    query.project = selectedProject.value;
  }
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

  if (albumId) {
    selectedAlbum.value = albumId;
  }
};

const loadProjects = async () => {
  try {
    const response = await projectsApi.getAll();
    if (response.success) {
      projects.value = response.data.filter((project) => project.access_type === "owner");
      applyRouteSelection();
      await loadAlbums();
    }
  } catch (error) {
    console.error("Failed to load projects:", error);
  }
};

const loadAlbums = async () => {
  if (!selectedProject.value) {
    albums.value = [];
    return;
  }

  try {
    const response = await albumsApi.getByProject(selectedProject.value);
    if (response.success) {
      albums.value = response.data;

      if (!selectedAlbum.value && albums.value.length > 0) {
        selectedAlbum.value = String(albums.value[0].id);
        syncAlbumQuery();
      }
    }
  } catch (error) {
    console.error("Failed to load albums:", error);
  }
};

const syncAlbumQuery = () => {
  const query = {};
  if (selectedProject.value) {
    query.project = selectedProject.value;
  }
  if (selectedAlbum.value) {
    query.album = selectedAlbum.value;
  }
  router.replace({ query });
};

const openCreateModal = () => {
  if (!selectedProject.value) {
    alert("请先选择项目，再创建相册");
    return;
  }

  if (!editingAlbum.value) {
    form.value = { name: "", type: "custom" };
  }
  showCreateModal.value = true;
};

const saveAlbum = async () => {
  if (!selectedProject.value) {
    alert("请先选择项目");
    return;
  }

  try {
    if (editingAlbum.value) {
      await albumsApi.update(editingAlbum.value.id, form.value);
    } else {
      await albumsApi.create(Number(selectedProject.value), {
        ...form.value,
        project_id: Number(selectedProject.value),
      });
    }
    closeModal();
    await loadAlbums();
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "保存失败");
  }
};

const closeModal = () => {
  showCreateModal.value = false;
  editingAlbum.value = null;
  form.value = { name: "", type: "custom" };
};

const editAlbum = (album) => {
  editingAlbum.value = album;
  form.value = { name: album.name, type: album.type };
  showCreateModal.value = true;
};

const deleteAlbum = async (id) => {
  if (!confirm("确定要删除这个相册吗？")) return;

  try {
    await albumsApi.delete(id);
    await loadAlbums();
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "删除失败");
  }
};

const viewPhotos = (album) => {
  const query = {
    project: selectedProject.value,
    album: String(album.id),
  };

  if (route.query.showFeedback === "true" || Number(album.key_count || 0) > 0) {
    query.showFeedback = "true";
  }

  router.push({
    path: "/admin/photos",
    query,
  });
};

const manageKeys = async (album) => {
  currentAlbum.value = album;
  try {
    const response = await albumsApi.getKeys(album.id);
    if (response.success) {
      albumKeys.value = response.data;
    }
    showKeyModal.value = true;
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "加载密钥失败");
  }
};

const generateKey = async () => {
  try {
    const response = await albumsApi.createKey(currentAlbum.value.id, {
      allow_download: true,
      allow_selection: true,
      allow_comment: true,
      expires_at: null,
    });
    if (response.success) {
      albumKeys.value.push(response.data);
    }
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "生成失败");
  }
};

const disableKey = async (keyId) => {
  try {
    await albumsApi.disableKey(keyId);
    const key = albumKeys.value.find((item) => item.id === keyId);
    if (key) key.is_active = false;
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "操作失败");
  }
};

const resetKey = async (keyId) => {
  if (!confirm("确定要重置密钥吗？旧密钥会失效。")) return;

  try {
    const response = await albumsApi.resetKey(keyId);
    if (response.success) {
      const index = albumKeys.value.findIndex((item) => item.id === keyId);
      if (index !== -1) {
        albumKeys.value[index] = response.data;
      }
    }
  } catch (error) {
    alert(error.userMessage || error.response?.data?.detail || "操作失败");
  }
};

const copyUrl = async (url) => {
  await navigator.clipboard.writeText(url);
  alert("链接已复制");
};

const onProjectChange = async () => {
  syncProjectQuery();
  await loadAlbums();
};

watch(
  () => route.query.project,
  async () => {
    applyRouteSelection();
    await loadAlbums();
  }
);

onMounted(() => {
  loadProjects();
});
</script>

<style scoped>
.album-view {
  max-width: 1200px;
  margin: 0 auto;
}

.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.toolbar select {
  padding: 10px;
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  font-size: 14px;
}

.album-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.album-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.album-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.album-header h3 {
  margin: 0;
  font-size: 16px;
}

.type-badge,
.status {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 20px;
}

.type-badge.original {
  background: rgba(31, 95, 139, 0.1);
  color: #1f5f8b;
}

.type-badge.selected {
  background: rgba(35, 139, 69, 0.1);
  color: #238b45;
}

.type-badge.retouched {
  background: rgba(184, 134, 11, 0.1);
  color: #b8860b;
}

.type-badge.custom {
  background: rgba(101, 109, 118, 0.1);
  color: #656d76;
}

.album-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
  font-size: 13px;
  color: #94a3b8;
}

.album-actions,
.key-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn-primary,
.btn-secondary,
.btn-danger {
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.btn-primary {
  background: #1f5f8b;
  color: #fff;
}

.btn-secondary {
  background: #f1f5f9;
  color: #1f2a37;
}

.btn-danger {
  background: #fee2e2;
  color: #b42318;
}

.empty-state {
  text-align: center;
  padding: 60px;
  background: #fff;
  border-radius: 12px;
  color: #5b6b7c;
}

.empty-state.compact {
  padding: 24px;
}

.empty-state button {
  margin-top: 16px;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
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
  max-width: 420px;
  max-height: 80vh;
  overflow-y: auto;
}

.keys-modal {
  max-width: 640px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.project-hint {
  margin-bottom: 16px;
  color: #475467;
  font-size: 13px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 10px;
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}

.key-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.key-item {
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  padding: 16px;
}

.key-info {
  margin-bottom: 12px;
}

.key-code {
  font-family: monospace;
  font-size: 18px;
  font-weight: bold;
  color: #1f2a37;
}

.key-url {
  font-size: 13px;
  color: #5b6b7c;
  word-break: break-all;
}

.status.active {
  background: rgba(35, 139, 69, 0.1);
  color: #238b45;
}

.status.inactive {
  background: rgba(148, 163, 184, 0.1);
  color: #94a3b8;
}
</style>
