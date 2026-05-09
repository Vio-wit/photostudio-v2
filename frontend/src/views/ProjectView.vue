<template>
  <div class="project-view">
    <div class="toolbar">
      <button class="btn-primary" @click="showCreateModal = true">创建项目</button>
    </div>
    
    <div class="tabs">
      <button :class="{ active: activeTab === 'mine' }" @click="activeTab = 'mine'">我的项目</button>
      <button :class="{ active: activeTab === 'shared' }" @click="activeTab = 'shared'">分享给我</button>
    </div>
    
    <div class="project-grid">
      <div v-for="project in filteredProjects" :key="project.id" class="project-card">
        <div class="project-header">
          <h3>{{ project.name }}</h3>
          <span :class="['access-badge', project.access_type]">{{ accessTypeText[project.access_type] }}</span>
        </div>
        <p class="project-desc">{{ project.description || "暂无描述" }}</p>
        <div class="project-meta">
          <span>{{ project.photo_count }} 张照片</span>
          <span>{{ project.album_count }} 个相册</span>
        </div>
        <div class="project-actions">
          <button class="btn-secondary" @click="goToPhotos(project.id)">照片管理</button>
          <button class="btn-secondary" @click="goToAlbums(project.id)">相册管理</button>
          <button v-if="project.access_type === 'owner'" class="btn-secondary" @click="showShareModal(project)">分享</button>
          <button v-if="project.access_type === 'owner'" class="btn-danger" @click="deleteProject(project.id)">删除</button>
        </div>
      </div>
    </div>
    
    <div v-if="filteredProjects.length === 0" class="empty-state">
      <p>{{ activeTab === 'mine' ? '暂无项目' : '暂无分享给您的项目' }}</p>
      <button v-if="activeTab === 'mine'" class="btn-primary" @click="showCreateModal = true">创建项目</button>
    </div>

    <div v-if="showCreateModal" class="modal-overlay" @click.self="showCreateModal = false">
      <div class="modal">
        <h3>{{ editingProject ? '编辑项目' : '创建项目' }}</h3>
        <form @submit.prevent="saveProject">
          <div class="form-group">
            <label>项目名称</label>
            <input v-model="form.name" type="text" required placeholder="请输入项目名称" />
          </div>
          <div class="form-group">
            <label>项目描述</label>
            <textarea v-model="form.description" placeholder="请输入项目描述"></textarea>
          </div>
          <div class="form-actions">
            <button type="button" class="btn-secondary" @click="closeModal">取消</button>
            <button type="submit" class="btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="showShareModalData" class="modal-overlay" @click.self="showShareModalData = null">
      <div class="modal">
        <h3>分享项目</h3>
        <form @submit.prevent="shareProject">
          <div class="form-group">
            <label>分享给用户</label>
            <input v-model="shareForm.username" type="text" required placeholder="请输入用户名" />
          </div>
          <div class="form-group">
            <label>权限</label>
            <select v-model="shareForm.permission">
              <option value="view">查看</option>
              <option value="select">选片</option>
              <option value="upload">上传</option>
              <option value="manage">管理</option>
            </select>
          </div>
          <div class="form-actions">
            <button type="button" class="btn-secondary" @click="showShareModalData = null">取消</button>
            <button type="submit" class="btn-primary">分享</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { projectsApi } from "../api/projects";
import { sharesApi } from "../api/shares";

const router = useRouter();
const projects = ref([]);
const activeTab = ref("mine");
const showCreateModal = ref(false);
const editingProject = ref(null);
const showShareModalData = ref(null);

const form = ref({
  name: "",
  description: "",
});

const shareForm = ref({
  username: "",
  permission: "view",
});

const accessTypeText = {
  owner: "我的",
  shared: "分享给我",
};

const filteredProjects = computed(() => {
  return projects.value.filter((p) => {
    if (activeTab.value === "mine") {
      return p.access_type === "owner";
    }
    return p.access_type === "shared";
  });
});

const loadProjects = async () => {
  try {
    const response = await projectsApi.getAll();
    if (response.success) {
      projects.value = response.data;
    }
  } catch (error) {
    console.error("Failed to load projects:", error);
  }
};

const saveProject = async () => {
  try {
    if (editingProject.value) {
      await projectsApi.update(editingProject.value.id, form.value);
    } else {
      await projectsApi.create(form.value);
    }
    closeModal();
    loadProjects();
  } catch (error) {
    alert(error.response?.data?.detail || "保存失败");
  }
};

const closeModal = () => {
  showCreateModal.value = false;
  editingProject.value = null;
  form.value = { name: "", description: "" };
};

const showShareModal = (project) => {
  showShareModalData.value = project;
};

const shareProject = async () => {
  try {
    await sharesApi.create({
      resource_type: "project",
      resource_id: showShareModalData.value.id,
      shared_with_username: shareForm.value.username,
      permission: shareForm.value.permission,
    });
    showShareModalData.value = null;
    shareForm.value = { username: "", permission: "view" };
    alert("分享成功");
  } catch (error) {
    alert(error.response?.data?.detail || "分享失败");
  }
};

const deleteProject = async (id) => {
  if (!confirm("确定要删除这个项目吗？")) return;
  try {
    await projectsApi.delete(id);
    loadProjects();
  } catch (error) {
    alert(error.response?.data?.detail || "删除失败");
  }
};

const goToPhotos = (projectId) => {
  router.push({ path: "/admin/photos", query: { project: String(projectId) } });
};

const goToAlbums = (projectId) => {
  router.push({ path: "/admin/albums", query: { project: String(projectId) } });
};

onMounted(() => {
  loadProjects();
});
</script>

<style scoped>
.project-view {
  max-width: 1200px;
  margin: 0 auto;
}

.toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 20px;
}

.tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
}

.tabs button {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  background: #fff;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.tabs button.active {
  background: #1f5f8b;
  color: #fff;
}

.project-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.project-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.project-header h3 {
  margin: 0;
  font-size: 16px;
}

.access-badge {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 20px;
}

.access-badge.owner {
  background: rgba(35, 139, 69, 0.1);
  color: #238b45;
}

.access-badge.shared {
  background: rgba(31, 95, 139, 0.1);
  color: #1f5f8b;
}

.project-desc {
  margin: 0 0 12px 0;
  color: #5b6b7c;
  font-size: 14px;
}

.project-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
  font-size: 13px;
  color: #94a3b8;
}

.project-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn-primary {
  background: #1f5f8b;
  color: #fff;
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #174a6d;
}

.btn-secondary {
  background: #f1f5f9;
  color: #1f2a37;
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.2s;
}

.btn-secondary:hover {
  background: #e2e8f0;
}

.btn-danger {
  background: #fee2e2;
  color: #b42318;
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.2s;
}

.btn-danger:hover {
  background: #fecaca;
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

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
}

.form-group input,
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 10px;
  border: 1px solid #d7e0e8;
  border-radius: 8px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-group textarea {
  min-height: 80px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}
</style>
