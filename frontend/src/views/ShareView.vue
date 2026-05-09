<template>
  <div class="share-view">
    <div class="tabs">
      <button :class="{ active: activeTab === 'sent' }" @click="activeTab = 'sent'">我分享出去的</button>
      <button :class="{ active: activeTab === 'received' }" @click="activeTab = 'received'">别人分享给我的</button>
    </div>

    <div v-if="activeTab === 'sent'" class="share-list">
      <table>
        <thead>
          <tr>
            <th>资源类型</th>
            <th>资源名称</th>
            <th>分享给谁</th>
            <th>权限</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="share in sentShares" :key="share.id">
            <td>{{ resourceTypeText[share.resource_type] }}</td>
            <td>{{ share.resource_name }}</td>
            <td>{{ share.shared_with_username }}</td>
            <td>{{ permissionText[share.permission] }}</td>
            <td>{{ formatDate(share.created_at) }}</td>
            <td>
              <button class="btn-danger" @click="cancelShare(share.id)">取消分享</button>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-if="sentShares.length === 0" class="empty-state">
        <p>暂无分享记录</p>
      </div>
    </div>

    <div v-if="activeTab === 'received'" class="share-list">
      <table>
        <thead>
          <tr>
            <th>资源类型</th>
            <th>资源名称</th>
            <th>拥有者</th>
            <th>我的权限</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="share in receivedShares" :key="share.id">
            <td>{{ resourceTypeText[share.resource_type] }}</td>
            <td>{{ share.resource_name }}</td>
            <td>{{ share.owner_username }}</td>
            <td>{{ permissionText[share.permission] }}</td>
            <td>
              <button class="btn-primary" @click="openResource(share)">打开</button>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-if="receivedShares.length === 0" class="empty-state">
        <p>暂无收到的分享</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from "vue";
import { useRouter } from "vue-router";
import { sharesApi } from "../api/shares";

const router = useRouter();
const activeTab = ref("sent");
const sentShares = ref([]);
const receivedShares = ref([]);

const resourceTypeText = {
  project: "项目",
  album: "相册",
};

const permissionText = {
  view: "查看",
  select: "选片",
  upload: "上传",
  manage: "管理",
};

const formatDate = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleDateString("zh-CN");
};

const loadSentShares = async () => {
  try {
    const response = await sharesApi.getMine();
    if (response.success) {
      sentShares.value = response.data;
    }
  } catch (error) {
    console.error("Failed to load sent shares:", error);
  }
};

const loadReceivedShares = async () => {
  try {
    const response = await sharesApi.getReceived();
    if (response.success) {
      receivedShares.value = response.data;
    }
  } catch (error) {
    console.error("Failed to load received shares:", error);
  }
};

const cancelShare = async (id) => {
  if (!confirm("确定要取消分享吗？")) return;
  try {
    await sharesApi.delete(id);
    sentShares.value = sentShares.value.filter(s => s.id !== id);
  } catch (error) {
    alert(error.response?.data?.detail || "操作失败");
  }
};

const openResource = (share) => {
  if (share.resource_type === "project") {
    router.push({ path: "/admin/photos", query: { project: String(share.resource_id) } });
  } else if (share.resource_type === "album") {
    router.push({ path: "/admin/albums", query: { project: String(share.project_id || ""), album: String(share.resource_id) } });
  }
};

onMounted(() => {
  loadSentShares();
  loadReceivedShares();
});

watch(activeTab, (newTab) => {
  if (newTab === "sent") loadSentShares();
  else loadReceivedShares();
});
</script>

<style scoped>
.share-view {
  max-width: 1200px;
  margin: 0 auto;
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

.share-list {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  overflow: hidden;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: #f8fafc;
}

th, td {
  padding: 14px 16px;
  text-align: left;
  border-bottom: 1px solid #f1f5f9;
}

th {
  font-weight: 600;
  color: #5b6b7c;
  font-size: 13px;
}

td {
  color: #1f2a37;
  font-size: 14px;
}

.btn-primary {
  background: #1f5f8b;
  color: #fff;
  border: none;
  padding: 6px 14px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
}

.btn-danger {
  background: #fee2e2;
  color: #b42318;
  border: none;
  padding: 6px 14px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
}

.empty-state {
  text-align: center;
  padding: 60px;
  color: #5b6b7c;
}
</style>
