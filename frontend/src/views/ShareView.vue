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

    <div v-if="activeTab === 'received'" class="key-access-section">
      <div class="key-input-container">
        <input 
          v-model="accessKey" 
          type="text" 
          placeholder="输入密钥访问相册" 
          class="key-input"
          maxlength="10"
        />
        <button class="btn-primary key-submit-btn" @click="accessAlbumByKey">访问相册</button>
      </div>
    </div>

    <div v-if="activeTab === 'mine'" class="stats-panel">
      <div class="stat-card">
        <span class="stat-value">{{ stats.keyShares }}</span>
        <span class="stat-label">密钥分享</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">{{ stats.totalPhotos }}</span>
        <span class="stat-label">总照片</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">{{ stats.operatedPhotos }}</span>
        <span class="stat-label">已操作</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">{{ stats.favoritePhotos }}</span>
        <span class="stat-label">收藏</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">{{ stats.retouchPhotos }}</span>
        <span class="stat-label">精修</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">{{ stats.rejectedPhotos }}</span>
        <span class="stat-label">拒绝</span>
      </div>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="currentShares.length === 0" class="empty">
      <p>{{ activeTab === 'mine' ? '暂无分享记录' : '暂无收到的分享' }}</p>
    </div>

    <div v-else class="shares-list">
      <div v-for="share in currentShares" :key="share.id" :class="['share-item', { 'key-share': share.share_type === 'key' }]">
        <div class="share-badge" v-if="share.share_type === 'key'">密钥分享</div>
        <div class="share-badge user-share" v-else-if="share.share_type === 'user'">用户分享</div>
        <div class="share-badge key-access" v-else-if="share.share_type === 'key_access'">密钥访问</div>
        
        <div class="share-info">
          <div class="share-title">{{ share.resource_name }}</div>
          <div class="share-subtitle">
            {{ formatResourceType(share.resource_type) }}
            <span v-if="share.share_type === 'key'" class="key-permissions">
              · {{ share.allow_download ? '下载' : '' }}
              {{ share.allow_selection ? '选片' : '' }}
              {{ share.allow_comment ? '评论' : '' }}
            </span>
            <span v-else>· {{ share.permission }}</span>
          </div>
        </div>

        <div v-if="share.share_type === 'key'" class="share-key-info">
          <div class="key-code">{{ share.key }}</div>
          <div class="key-url">{{ share.access_url }}</div>
        </div>

        <div class="share-meta">
          <div v-if="share.share_type === 'user'" class="share-user">
            {{ activeTab === 'mine' ? `分享给: ${share.shared_with_name}` : `拥有者: ${share.owner_name}` }}
          </div>
          <div v-if="share.share_type === 'key'" class="share-status">
            <span :class="['status', share.is_active ? 'active' : 'inactive']">
              {{ share.is_active ? '已启用' : '已停用' }}
            </span>
          </div>
        </div>

        <div v-if="share.feedback_stats" class="share-feedback">
          <span class="feedback-count">反馈: {{ share.feedback_stats.operated || share.feedback_stats.selected_photos }}/{{ share.feedback_stats.total || share.feedback_stats.total_photos }}</span>
          <span v-if="(share.feedback_stats.favorite || share.feedback_stats.favorite_photos) > 0" class="feedback-item">❤️ {{ share.feedback_stats.favorite || share.feedback_stats.favorite_photos }}</span>
          <span v-if="(share.feedback_stats.retouch || share.feedback_stats.retouch_candidate_photos) > 0" class="feedback-item">✨ {{ share.feedback_stats.retouch || share.feedback_stats.retouch_candidate_photos }}</span>
          <span v-if="(share.feedback_stats.rejected || share.feedback_stats.rejected_photos) > 0" class="feedback-item">❌ {{ share.feedback_stats.rejected || share.feedback_stats.rejected_photos }}</span>
        </div>

        <div v-if="share.share_type === 'key'" class="share-photos">
          <button 
            class="toggle-photos-btn" 
            @click="togglePhotos(share.id)"
          >
            {{ expandedShares.includes(share.id) ? '收起图片' : `查看图片 (${share.photos?.length || 0})` }}
          </button>
          <div v-if="expandedShares.includes(share.id)" class="photos-grid">
            <div
              v-for="photo in share.photos"
              :key="photo.id"
              class="photo-item"
              @click="openPhotoFeedback(photo)"
            >
              <img :src="photo.thumbnail_url || photo.url" :alt="photo.filename" />
              <div class="photo-feedback-count">{{ photo.feedback_count || 0 }}</div>
              <div class="photo-feedback-hint">点击查看反馈</div>
              <div v-show="hoveredPhotoId === photo.id" class="photo-feedback-tooltip">
                <div class="tooltip-title">{{ photo.filename }}</div>
                <template v-if="photo.feedback_entries?.length">
                  <div
                    v-for="entry in photo.feedback_entries"
                    :key="entry.id"
                    class="tooltip-entry"
                  >
                    <div class="tooltip-entry-header">
                      <span class="tooltip-visitor">{{ entry.visitor_name || "匿名访客" }}</span>
                      <span class="tooltip-key">{{ entry.key }}</span>
                    </div>
                    <div class="tooltip-tags">
                      <span v-if="entry.is_favorite" class="tooltip-tag favorite">收藏</span>
                      <span v-if="entry.is_retouch_candidate" class="tooltip-tag retouch">精修</span>
                      <span v-if="entry.is_rejected" class="tooltip-tag rejected">拒绝</span>
                      <span
                        v-if="!entry.is_favorite && !entry.is_retouch_candidate && !entry.is_rejected"
                        class="tooltip-tag neutral"
                      >
                        已查看
                      </span>
                    </div>
                    <div v-if="entry.comment" class="tooltip-comment">{{ entry.comment }}</div>
                  </div>
                </template>
                <div v-else class="tooltip-empty">暂无反馈</div>
              </div>
            </div>
          </div>
        </div>

        <div class="share-actions">
          <button
            v-if="activeTab === 'mine' && share.share_type === 'user'"
            class="btn-danger"
            @click="deleteShare(share.id)"
          >取消分享</button>
          <button
            v-if="activeTab === 'mine' && share.share_type === 'key'"
            class="btn-secondary"
            @click="toggleKeyStatus(share)"
          >{{ share.is_active ? '停用' : '启用' }}</button>
          <button
            v-if="activeTab === 'mine' && share.share_type === 'key'"
            class="btn-secondary"
            @click="copyKeyUrl(share.access_url)"
          >复制链接</button>
          <button
            v-if="activeTab === 'received'"
            class="btn-secondary"
            @click="openSharedResource(share)"
          >打开</button>
          <button
            v-if="activeTab === 'received' && share.share_type === 'key_access'"
            class="btn-danger"
            @click="removeKeyAccess(share.share_id)"
          >移除</button>
          <button
            v-if="share.share_type === 'key'"
            class="btn-primary"
            @click="viewFeedback(share)"
          >查看反馈</button>
        </div>
      </div>
    </div>

    <div v-if="showFeedbackModal" class="modal-overlay" @click="showFeedbackModal = false">
      <div class="modal-content feedback-modal" @click.stop>
        <div class="modal-header">
          <h3>{{ currentFeedbackShare?.resource_name }} - 客户反馈详情</h3>
          <button class="modal-close" @click="showFeedbackModal = false">×</button>
        </div>
        <div v-if="currentFeedbackShare?.feedback_stats" class="feedback-summary">
          <div class="summary-grid">
            <div class="summary-item">
              <span class="summary-value">{{ currentFeedbackShare.feedback_stats.total_photos }}</span>
              <span class="summary-label">总照片数</span>
            </div>
            <div class="summary-item">
              <span class="summary-value">{{ currentFeedbackShare.feedback_stats.selected_photos }}</span>
              <span class="summary-label">已操作</span>
            </div>
            <div class="summary-item">
              <span class="summary-value">{{ currentFeedbackShare.feedback_stats.favorite_photos }}</span>
              <span class="summary-label">收藏</span>
            </div>
            <div class="summary-item">
              <span class="summary-value">{{ currentFeedbackShare.feedback_stats.retouch_candidate_photos }}</span>
              <span class="summary-label">精修候选</span>
            </div>
            <div class="summary-item">
              <span class="summary-value">{{ currentFeedbackShare.feedback_stats.rejected_photos }}</span>
              <span class="summary-label">拒绝</span>
            </div>
          </div>
        </div>
        <div class="modal-actions">
          <button class="btn-secondary" @click="showFeedbackModal = false">关闭</button>
          <button class="btn-primary" @click="goToPhotoFeedback">查看照片反馈</button>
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

    <div v-if="selectedPhotoFeedback" class="modal-overlay" @click="closePhotoFeedback">
      <div class="modal-content photo-feedback-modal" @click.stop>
        <div class="modal-header">
          <h3>{{ selectedPhotoFeedback.filename }} - 反馈详情</h3>
          <button class="modal-close" @click="closePhotoFeedback">×</button>
        </div>
        <div class="photo-feedback-preview">
          <img
            :src="selectedPhotoFeedback.original_url || selectedPhotoFeedback.thumbnail_url || selectedPhotoFeedback.url"
            :alt="selectedPhotoFeedback.filename"
          />
        </div>
        <div v-if="selectedPhotoFeedback.feedback_entries?.length" class="photo-feedback-list">
          <div
            v-for="entry in selectedPhotoFeedback.feedback_entries"
            :key="entry.id"
            class="photo-feedback-entry"
          >
            <div class="photo-feedback-entry-header">
              <span class="photo-feedback-visitor">{{ entry.visitor_name || "匿名访客" }}</span>
              <span class="photo-feedback-key">{{ entry.key }}</span>
            </div>
            <div class="photo-feedback-tags">
              <span v-if="entry.is_favorite" class="tooltip-tag favorite">收藏</span>
              <span v-if="entry.is_retouch_candidate" class="tooltip-tag retouch">精修</span>
              <span v-if="entry.is_rejected" class="tooltip-tag rejected">拒绝</span>
              <span
                v-if="!entry.is_favorite && !entry.is_retouch_candidate && !entry.is_rejected"
                class="tooltip-tag neutral"
              >
                已查看
              </span>
            </div>
            <div v-if="entry.comment" class="photo-feedback-comment">{{ entry.comment }}</div>
          </div>
        </div>
        <div v-else class="tooltip-empty">暂无反馈</div>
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
import { photosApi } from "../api/photos";

const router = useRouter();

const activeTab = ref("mine");
const myShares = ref([]);
const receivedShares = ref([]);
const users = ref([]);
const resources = ref([]);
const loading = ref(false);
const showShareModal = ref(false);
const showFeedbackModal = ref(false);
const currentFeedbackShare = ref(null);
const expandedShares = ref([]);
const accessKey = ref('');
const hoveredPhotoId = ref(null);
const selectedPhotoFeedback = ref(null);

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

const stats = computed(() => {
  const keyShares = myShares.value.filter(s => s.share_type === 'key');
  
  let totalPhotos = 0;
  let operatedPhotos = 0;
  let favoritePhotos = 0;
  let retouchPhotos = 0;
  let rejectedPhotos = 0;
  
  keyShares.forEach(share => {
    if (share.feedback_stats) {
      totalPhotos += share.feedback_stats.total || share.feedback_stats.total_photos || 0;
      operatedPhotos += share.feedback_stats.operated || share.feedback_stats.selected_photos || 0;
      favoritePhotos += share.feedback_stats.favorite || share.feedback_stats.favorite_photos || 0;
      retouchPhotos += share.feedback_stats.retouch || share.feedback_stats.retouch_candidate_photos || 0;
      rejectedPhotos += share.feedback_stats.rejected || share.feedback_stats.rejected_photos || 0;
    }
  });
  
  return {
    keyShares: keyShares.length,
    totalPhotos,
    operatedPhotos,
    favoritePhotos,
    retouchPhotos,
    rejectedPhotos
  };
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
      const [userSharesResult, keySharesResult] = await Promise.all([
        sharesApi.getMine(),
        loadKeyShares()
      ]);
      
      const userShares = userSharesResult.success ? userSharesResult.data : [];
      userShares.forEach(s => s.share_type = 'user');
      
      const keyShares = keySharesResult || [];
      keyShares.forEach(s => s.share_type = 'key');
      
      myShares.value = [...keyShares, ...userShares];
    } else {
      const [receivedResult, accessibleResult] = await Promise.all([
        sharesApi.getReceived(),
        albumsApi.getAccessibleAlbums()
      ]);
      
      const receivedUserShares = receivedResult.success
        ? receivedResult.data.map((s) => ({ ...s, share_type: "user" }))
        : [];
      const accessibleAlbums = accessibleResult.success
        ? accessibleResult.data.map((s) => ({ ...s, share_type: "key_access" }))
        : [];

      receivedShares.value = [...receivedUserShares, ...accessibleAlbums];
    }
  } catch (err) {
    alert(err.response?.data?.detail || "加载分享失败");
  } finally {
    loading.value = false;
  }
}

async function accessAlbumByKey() {
  if (!accessKey.value.trim()) {
    alert("请输入密钥");
    return;
  }
  
  try {
    const result = await albumsApi.validateKey(accessKey.value.trim().toUpperCase());
    if (result.success) {
      router.push({
        path: "/admin/photos",
        query: {
          project: String(result.data.project_id),
          album: String(result.data.album_id),
          showFeedback: "true",
        },
      });
      accessKey.value = '';
    } else {
      alert(result.detail || "访问失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "密钥无效或已过期");
  }
}

async function loadKeyShares() {
  try {
    const projectsResult = await projectsApi.getProjects();
    if (!projectsResult.success) return [];
    
    const keyShares = [];
    
    for (const project of projectsResult.data) {
      if (project.access_type !== 'owner') continue;
      
      const albumsResult = await albumsApi.getByProject(project.id);
      if (!albumsResult.success) continue;
      
      for (const album of albumsResult.data) {
        const [keysResult, summaryResult, photosResult, selectionsResult] = await Promise.all([
          albumsApi.getKeys(album.id),
          albumsApi.getSelectionsSummary(album.id),
          photosApi.getByProject(project.id, album.id),
          albumsApi.getSelections(album.id),
        ]);
        if (!keysResult.success) continue;

        const feedback_stats = summaryResult.success ? summaryResult.data : null;
        const albumSelections = selectionsResult.success ? selectionsResult.data : [];
        const albumSelectionsByKey = albumSelections.reduce((acc, selection) => {
          if (!acc[selection.key]) {
            acc[selection.key] = {};
          }
          if (!acc[selection.key][selection.photo_id]) {
            acc[selection.key][selection.photo_id] = [];
          }
          acc[selection.key][selection.photo_id].push(selection);
          return acc;
        }, {});

        for (const key of keysResult.data) {
          const keySelectionsByPhoto = albumSelectionsByKey[key.key] || {};
          const photos = photosResult.success ? photosResult.data.map(p => ({
            id: p.id,
            filename: p.filename,
            url: p.url,
            thumbnail_url: p.thumbnail_url,
            feedback_count: (keySelectionsByPhoto[p.id] || []).length,
            feedback_entries: keySelectionsByPhoto[p.id] || [],
          })) : [];

          keyShares.push({
            id: `key_${key.id}`,
            resource_type: 'album',
            resource_name: `${project.name} - ${album.name}`,
            project_id: project.id,
            album_id: album.id,
            key: key.key,
            access_url: key.access_url,
            is_active: key.is_active,
            allow_download: key.allow_download,
            allow_selection: key.allow_selection,
            allow_comment: key.allow_comment,
            expires_at: key.expires_at,
            feedback_stats,
            photos
          });
        }
      }
    }
    
    return keyShares;
  } catch (err) {
    console.error("加载密钥分享失败:", err);
    return [];
  }
}

async function togglePhotos(shareId) {
  const index = expandedShares.value.indexOf(shareId);
  if (index > -1) {
    expandedShares.value.splice(index, 1);
  } else {
    expandedShares.value.push(shareId);
  }
}

async function removeKeyAccess(shareId) {
  if (!confirm("确定要移除这个相册的访问权限吗？")) return;
  try {
    const result = await sharesApi.delete(shareId);
    if (result.success) {
      loadShares();
    } else {
      alert(result.detail || "移除失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "移除失败");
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
          const albumsResult = await albumsApi.getByProject(project.id);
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

async function toggleKeyStatus(share) {
  try {
    const keyId = share.id.replace('key_', '');
    const result = share.is_active 
      ? await albumsApi.disableKey(keyId)
      : await albumsApi.enableKey(keyId);
    
    if (result.success) {
      share.is_active = !share.is_active;
    } else {
      alert(result.detail || "操作失败");
    }
  } catch (err) {
    alert(err.response?.data?.detail || "操作失败");
  }
}

async function copyKeyUrl(url) {
  try {
    await navigator.clipboard.writeText(url);
    alert("链接已复制");
  } catch (err) {
    alert("复制失败");
  }
}

async function viewFeedback(share) {
  currentFeedbackShare.value = share;
  showFeedbackModal.value = true;
}

function openPhotoFeedback(photo) {
  selectedPhotoFeedback.value = photo;
}

function closePhotoFeedback() {
  selectedPhotoFeedback.value = null;
}

function openSharedResource(share) {
  const query = {};

  if (share.resource_type === "project") {
    query.project = String(share.resource_id);
  } else if (share.resource_type === "album") {
    query.project = String(share.project_id || 0);
    query.album = String(share.resource_id || share.album_id);
  }

  if (
    share.share_type === "key_access" ||
    share.share_type === "key" ||
    share.resource_type === "album"
  ) {
    query.showFeedback = "true";
  }

  router.push({ path: "/admin/photos", query });
}

function goToPhotoFeedback() {
  if (currentFeedbackShare.value) {
    showFeedbackModal.value = false;
    router.push({
      path: '/admin/photos',
      query: {
        project: currentFeedbackShare.value.project_id,
        album: currentFeedbackShare.value.album_id,
        showFeedback: 'true'
      }
    });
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

.key-access-section {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 16px;
}
.key-input-container {
  display: flex;
  gap: 12px;
}
.key-input {
  flex: 1;
  padding: 10px 16px;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  font-family: monospace;
  letter-spacing: 2px;
  text-transform: uppercase;
}
.key-input:focus {
  outline: none;
  border-color: #1f5f8b;
}
.key-submit-btn {
  padding: 10px 24px;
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

.stats-panel {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 12px;
  padding: 16px;
  background: #fff;
  border-radius: 12px;
}
.stat-card {
  text-align: center;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
}
.stat-value {
  display: block;
  font-size: 24px;
  font-weight: bold;
  color: #1f5f8b;
}
.stat-label {
  display: block;
  font-size: 12px;
  color: #6b7280;
  margin-top: 4px;
}

.shares-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.share-item {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
  background: #fff;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
}
.share-item.key-share {
  border-left: 4px solid #f59e0b;
}
.share-badge {
  position: absolute;
  top: 16px;
  right: 16px;
  padding: 3px 8px;
  background: #f59e0b;
  color: #fff;
  font-size: 11px;
  border-radius: 4px;
}
.share-badge.user-share {
  background: #1f5f8b;
}
.share-badge.key-access {
  background: #8b5cf6;
}
.share-info {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}
.share-title {
  font-weight: 600;
  color: #1f2937;
  font-size: 15px;
}
.share-subtitle {
  font-size: 13px;
  color: #6b7280;
  margin-top: 4px;
}
.key-permissions {
  margin-left: 8px;
}
.share-key-info {
  display: flex;
  gap: 12px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
}
.key-code {
  font-family: monospace;
  font-weight: bold;
  color: #dc2626;
  font-size: 14px;
}
.key-url {
  font-size: 12px;
  color: #6b7280;
  word-break: break-all;
  flex: 1;
}
.share-meta {
  display: flex;
  gap: 16px;
}
.share-user {
  font-size: 13px;
  color: #4b5563;
}
.share-status .status {
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
}
.status.active {
  background: rgba(34, 197, 94, 0.1);
  color: #22c55e;
}
.status.inactive {
  background: rgba(156, 163, 175, 0.1);
  color: #9ca3af;
}
.share-feedback {
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 8px 12px;
  background: #f0fdf4;
  border-radius: 8px;
}
.feedback-count {
  font-size: 13px;
  color: #16a34a;
  font-weight: 500;
}
.feedback-item {
  font-size: 13px;
}

.share-photos {
  border-top: 1px solid #e5e7eb;
  padding-top: 12px;
}
.toggle-photos-btn {
  background: #f8fafc;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  padding: 6px 12px;
  font-size: 13px;
  color: #64748b;
  cursor: pointer;
  margin-bottom: 12px;
}
.toggle-photos-btn:hover {
  background: #f1f5f9;
}
.photos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 8px;
}
.photo-item {
  position: relative;
  aspect-ratio: 1;
  border-radius: 8px;
  overflow: hidden;
  background: #f8fafc;
  cursor: pointer;
}
.photo-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.photo-feedback-count {
  position: absolute;
  bottom: 4px;
  right: 4px;
  background: rgba(0, 0, 0, 0.7);
  color: #fff;
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 4px;
}
.photo-feedback-hint {
  position: absolute;
  top: 6px;
  left: 6px;
  background: rgba(15, 23, 42, 0.72);
  color: #fff;
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 4px;
}
.photo-feedback-tooltip {
  position: absolute;
  left: 8px;
  right: 8px;
  bottom: 8px;
  max-height: calc(100% - 16px);
  overflow-y: auto;
  background: rgba(15, 23, 42, 0.94);
  color: #fff;
  border-radius: 8px;
  padding: 10px;
  z-index: 2;
  box-shadow: 0 10px 24px rgba(15, 23, 42, 0.28);
}
.tooltip-title {
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 8px;
  word-break: break-all;
}
.tooltip-entry + .tooltip-entry {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid rgba(255, 255, 255, 0.14);
}
.tooltip-entry-header {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  font-size: 11px;
}
.tooltip-visitor {
  font-weight: 600;
}
.tooltip-key {
  color: #cbd5e1;
  font-family: monospace;
}
.tooltip-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 6px;
}
.tooltip-tag {
  padding: 2px 6px;
  border-radius: 999px;
  font-size: 11px;
  line-height: 1.4;
}
.tooltip-tag.favorite {
  background: rgba(239, 68, 68, 0.2);
  color: #fecaca;
}
.tooltip-tag.retouch {
  background: rgba(250, 204, 21, 0.2);
  color: #fde68a;
}
.tooltip-tag.rejected {
  background: rgba(248, 113, 113, 0.2);
  color: #fecaca;
}
.tooltip-tag.neutral {
  background: rgba(148, 163, 184, 0.2);
  color: #e2e8f0;
}
.tooltip-comment {
  margin-top: 6px;
  font-size: 11px;
  color: #e2e8f0;
  line-height: 1.5;
  word-break: break-word;
}
.tooltip-empty {
  font-size: 11px;
  color: #cbd5e1;
}
.photo-feedback-modal {
  width: min(720px, 92vw);
  max-height: 88vh;
  overflow-y: auto;
}
.photo-feedback-preview {
  margin-bottom: 16px;
  border-radius: 10px;
  overflow: hidden;
  background: #f8fafc;
}
.photo-feedback-preview img {
  width: 100%;
  max-height: 360px;
  object-fit: contain;
  display: block;
}
.photo-feedback-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.photo-feedback-entry {
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 12px;
  background: #fff;
}
.photo-feedback-entry-header {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  font-size: 13px;
}
.photo-feedback-visitor {
  font-weight: 600;
  color: #111827;
}
.photo-feedback-key {
  color: #64748b;
  font-family: monospace;
}
.photo-feedback-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}
.photo-feedback-comment {
  margin-top: 8px;
  font-size: 13px;
  line-height: 1.6;
  color: #475467;
  white-space: pre-wrap;
}
.share-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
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
.modal-content {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  width: 400px;
}
.modal-content.feedback-modal {
  width: 500px;
}
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.modal-header h3 {
  margin: 0;
}
.modal-close {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 50%;
  background: #f3f4f6;
  color: #6b7280;
  font-size: 18px;
  cursor: pointer;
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

.feedback-summary {
  margin-bottom: 16px;
}
.summary-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
}
.summary-item {
  text-align: center;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
}
.summary-value {
  display: block;
  font-size: 20px;
  font-weight: bold;
  color: #1f5f8b;
}
.summary-label {
  display: block;
  font-size: 11px;
  color: #6b7280;
  margin-top: 4px;
}
</style>
