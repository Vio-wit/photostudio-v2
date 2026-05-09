<template>
  <div class="projects">
    <div class="toolbar">
      <button class="btn-primary" @click="showCreateModal = true">
        + 创建项目
      </button>
    </div>

    <div class="tabs">
      <button
        :class="['tab', { active: activeTab === 'mine' }]"
        @click="activeTab = 'mine'"
      >
        我的项目
      </button>
      <button
        :class="['tab', { active: activeTab === 'shared' }]"
        @click="activeTab = 'shared'"
      >
        分享给我
      </button>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="filteredProjects.length === 0" class="empty">
      <p>暂无{{ activeTab === 'mine' ? '我的' : '分享给我的' }}项目</p>
    </div>

    <div v-else class="projects-list">
      <div v-for="project in filteredProjects" :key="project.id" class="project-card">
        <div class="project-header">
          <h3>{{ project.name }}</h3>
          <span :class="['badge', project.access_type]">
            {{ project.access_type === 'owner' ? '我的' : '分享' }}
          </span>
        </div>
        <p class="project-desc">{{ project.description || '暂无描述' }}</p>
        <div class="project-meta">
          <span>{{ project.permission }}</span>
          <span>{{ project.created_at }}</span>
        </div>
        <div class="project-actions">
          <button class="btn-secondary" @click="goToAlbums(project.id)">相册管理</button>
          <button class="btn-secondary" @click="goToPhotos(project.id)">照片管理</button>
          <button class="btn-secondary" @click="editProject(project)">编辑</button>
          <button
            v-if="project.access_type === 'owner'"
            class="btn-danger"
            @click="deleteProject(project.id)"
          >
            删除
          </button>
        </div>
      </div>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <h3>{{ editingProject ? '编辑项目' : '创建项目' }}</h3>
        <form @submit.prevent="saveProject">
          <label>
            项目名称
            <input v-model="form.name" type="text" required />
          </label>
          <label>
            项目描述
            <textarea v-model="form.description"></textarea>
          </label>
          <div class="modal-actions">
            <button type="button" class="btn-secondary" @click="closeModal">取消</button>
            <button type="submit" class="btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { projectsApi } from "../api/projects";

const projects = ref([]);
const loading = ref(false);
const activeTab = ref("mine");
const showCreateModal = ref(false);
const editingProject = ref(null);

const form = ref({
  name: "",
  description: "",
});

const filteredProjects = computed(() => {
  if (activeTab.value === "mine") {
    return projects.value.filter((p) => p.access_type === "owner");
  }
  return projects.value.filter((p) => p.access_type === "shared");
});

async function loadProjects() {
  loading.value = true;
  try {
    const result = await projectsApi.getProjects();
    if (result.success) {
      projects.value = result.data;
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载项目失败");
  } finally {
    loading.value = false;
  }
}

function editProject(project) {
  editingProject.value = project;
  form.value = {
    name: project.name,
    description: project.description || "",
  };
  showCreateModal.value = true;
}

async function saveProject() {
  try {
    let result;
    if (editingProject.value) {
      result = await projectsApi.updateProject(editingProject.value.id, form.value);
    } else {
      result = await projectsApi.createProject(form.value);
    }
    if (result.success) {
      closeModal();
      loadProjects();
    } else {
      alert(result.detail || "保存失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "保存失败");
  }
}

async function deleteProject(id) {
  if (!confirm("确定要删除这个项目吗？")) return;
  try {
    const result = await projectsApi.deleteProject(id);
    if (result.success) {
      loadProjects();
    } else {
      alert(result.detail || "删除失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "删除失败");
  }
}

function goToAlbums(projectId) {
  window.location.href = `/admin/albums?project=${projectId}`;
}

function goToPhotos(projectId) {
  window.location.href = `/admin/photos?project=${projectId}`;
}

function closeModal() {
  showCreateModal.value = false;
  editingProject.value = null;
  form.value = { name: "", description: "" };
}

onMounted(() => {
  loadProjects();
});
</script>

<style scoped>
.projects {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.toolbar {
  display: flex;
  justify-content: flex-end;
}
.btn-primary {
  background: #1f5f8b;
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.btn-primary:hover {
  background: #174a6d;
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
.tabs {
  display: flex;
  gap: 8px;
}
.tab {
  padding: 8px 16px;
  border: none;
  background: #fff;
  border-radius: 8px;
  cursor: pointer;
}
.tab.active {
  background: #1f5f8b;
  color: #fff;
}
.loading,
.empty {
  padding: 48px;
  text-align: center;
  background: #fff;
  border-radius: 12px;
  color: #6b7280;
}
.projects-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}
.project-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}
.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.project-header h3 {
  margin: 0;
  font-size: 16px;
}
.badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.badge.owner {
  background: #dbeafe;
  color: #1d4ed8;
}
.badge.shared {
  background: #dcfce7;
  color: #16a34a;
}
.project-desc {
  margin: 0 0 12px;
  font-size: 14px;
  color: #6b7280;
}
.project-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
  font-size: 12px;
  color: #9ca3af;
}
.project-actions {
  display: flex;
  gap: 8px;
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
.modal-content label {
  display: block;
  margin-bottom: 12px;
}
.modal-content input,
.modal-content textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  margin-top: 4px;
}
.modal-content textarea {
  resize: vertical;
  min-height: 80px;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}
</style>
