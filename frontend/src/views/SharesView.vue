<template>
  <div class="shares">
    <div class="tabs">
      <button
        :class="['tab', { active: activeTab === 'mine' }]"
        @click="activeTab = 'mine'; loadShares()"
      >
        我分享出去的
      </button>
      <button
        :class="['tab', { active: activeTab === 'received' }]"
        @click="activeTab = 'received'; loadShares()"
      >
        别人分享给我的
      </button>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="currentShares.length === 0" class="empty">
      <p>{{ activeTab === 'mine' ? '暂无分享记录' : '暂无收到的分享' }}</p>
    </div>

    <div v-else class="shares-list">
      <div v-for="share in currentShares" :key="share.id" class="share-item">
        <div class="share-info">
          <div class="share-title">{{ share.resource_name }}</div>
          <div class="share-subtitle">
            {{ formatResourceType(share.resource_type) }} · {{ share.permission }}
          </div>
        </div>
        <div class="share-user">
          {{ activeTab === 'mine' ? `分享给: ${share.shared_with_name}` : `拥有者: ${share.owner_name}` }}
        </div>
        <div class="share-actions">
          <button
            v-if="activeTab === 'mine'"
            class="btn-danger"
            @click="deleteShare(share.id)"
          >取消分享</button>
          <button
            v-else
            class="btn-secondary"
            @click="openSharedResource(share)"
          >打开</button>
        </div>
      </div>
    </div>

    <div v-if="showShareModal" class="modal-overlay" @click="showShareModal = false">
      <div class="modal-content" @click.stop>
        <h3>创建分享</h3>
        <form @submit.prevent="createShare">
          <label>
            资源类型
            <select v-model="form.resource_type">
              <option value="project">项目</option>
              <option value="album">相册</option>
            </select>
          </label>
          <label>
            资源
            <select v-model="form.resource_id">
              <option value="">选择资源</option>
              <option v-for="r in availableResources" :key="r.id" :value="r.id">
                {{ r.name }}
              </option>
            </select>
          </label>
          <label>
            分享给用户
            <select v-model="form.shared_with_username">
              <option value="">选择用户</option>
              <option v-for="u in users" :key="u.id" :value="u.username">
                {{ u.username }} ({{ formatRole(u.role) }})
              </option>
            </select>
          </label>
          <label>
            权限
            <select v-model="form.permission">
              <option value="view">查看</option>
              <option value="select">选片</option>
              <option value="upload">上传</option>
              <option value="manage">管理</option>
            </select>
          </label>
          <div class="modal-actions">
            <button type="button" class="btn-secondary" @click="showShareModal = false">取消</button>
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
import { sharesApi } from "../api/shares";
import { projectsApi } from "../api/projects";
import { albumsApi } from "../api/albums";
import { usersApi } from "../api/users";

const router = useRouter();

const activeTab = ref("mine");
const myShares = ref([]);
const receivedShares = ref([]);
const users = ref([]);
const resources = ref([]);
const loading = ref(false);
const showShareModal = ref(false);

const form = ref({
  resource_type: "project",
  resource_id: "",
  shared_with_username: "",
  permission: "view",
});

const currentShares = computed(() => {
  return activeTab.value === "mine" ? myShares.value : receivedShares.value;
});

const availableResources = computed(() => {
  return resources.value.filter((r) => r.type === form.value.resource_type);
});

function formatResourceType(type) {
  return type === "project" ? "项目" : "相册";
}

function formatRole(role) {
  const roles = {
    admin: "管理员",
    owner: "所有者",
    photographer: "摄影师",
    customer: "客户",
  };
  return roles[role] || role;
}

async function loadShares() {
  loading.value = true;
  try {
    if (activeTab.value === "mine") {
      const result = await sharesApi.getMine();
      if (result.success) {
        myShares.value = result.data;
      }
    } else {
      const result = await sharesApi.getReceived();
      if (result.success) {
        receivedShares.value = result.data;
      }
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载分享失败");
  } finally {
    loading.value = false;
  }
}

async function loadResources() {
  try {
    const projectsResult = await projectsApi.getProjects();
    if (projectsResult.success) {
      const ownedProjects = projectsResult.data.filter((p) => p.access_type === "owner");
      ownedProjects.forEach((p) => resources.value.push({ id: p.id, name: p.name, type: "project" }));

      for (const project of ownedProjects) {
        try {
          const albumsResult = await albumsApi.getAlbums(project.id);
          if (albumsResult.success) {
            albumsResult.data.forEach((a) =>
              resources.value.push({ id: a.id, name: `${project.name} - ${a.name}`, type: "album" })
            );
          }
        } catch (err) {
          console.error(`加载项目 ${project.name} 的相册失败:`, err);
        }
      }
    }
  } catch (err) {
    console.error("加载资源失败:", err);
  }
}

async function loadUsers() {
  try {
    const result = await usersApi.getUsers();
    if (result.success) {
      users.value = result.data;
    }
  } catch (err) {
    console.error("加载用户失败:", err);
  }
}

async function createShare() {
  try {
    const result = await sharesApi.create(form.value);
    if (result.success) {
      showShareModal.value = false;
      loadShares();
    } else {
      alert(result.detail || "分享失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "分享失败");
  }
}

async function deleteShare(id) {
  if (!confirm("确定要取消这个分享吗？")) return;
  try {
    const result = await sharesApi.delete(id);
    if (result.success) {
      loadShares();
    } else {
      alert(result.detail || "取消分享失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "取消分享失败");
  }
}

function openSharedResource(share) {
  if (share.resource_type === "project") {
    router.push(`/admin/photos?project=${share.resource_id}`);
  } else if (share.resource_type === "album") {
    router.push(`/admin/photos?project=${share.project_id || 0}&album=${share.resource_id}`);
  }
}

onMounted(() => {
  loadShares();
  loadResources();
  loadUsers();
});
</script>

<style scoped>
.shares {
  display: flex;
  flex-direction: column;
  gap: 16px;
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
.shares-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.share-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: #fff;
  border-radius: 12px;
}
.share-info {
  flex: 1;
}
.share-title {
  font-weight: 500;
  color: #1f2937;
}
.share-subtitle {
  font-size: 13px;
  color: #6b7280;
  margin-top: 4px;
}
.share-user {
  font-size: 14px;
  color: #4b5563;
}
.share-actions {
  flex-shrink: 0;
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
</style>
