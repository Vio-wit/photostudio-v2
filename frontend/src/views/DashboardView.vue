<template>
  <div class="dashboard">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon">📁</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.projects }}</div>
          <div class="stat-label">项目总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">📷</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.photos }}</div>
          <div class="stat-label">照片总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">🖼️</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.albums }}</div>
          <div class="stat-label">相册总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">📅</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.bookings }}</div>
          <div class="stat-label">待处理预约</div>
        </div>
      </div>
    </div>
    
    <div class="recent-section">
      <h3>最近项目</h3>
      <div v-if="recentProjects.length > 0" class="project-list">
        <div v-for="project in recentProjects" :key="project.id" class="project-item">
          <div class="project-info">
            <div class="project-name">{{ project.name }}</div>
            <div class="project-meta">{{ project.photo_count }} 张照片 · {{ project.album_count }} 个相册</div>
          </div>
          <div class="project-date">{{ formatDate(project.created_at) }}</div>
        </div>
      </div>
      <div v-else class="empty-state">
        <p>暂无项目</p>
        <button class="btn-primary" @click="$router.push('/admin/projects')">创建项目</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { projectsApi } from "../api/projects";

const stats = ref({
  projects: 0,
  photos: 0,
  albums: 0,
  bookings: 0,
});

const recentProjects = ref([]);

const formatDate = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleDateString("zh-CN");
};

const loadStats = async () => {
  try {
    const [statsResponse, projectsResponse] = await Promise.all([
      projectsApi.getStats(),
      projectsApi.getAll(),
    ]);

    if (statsResponse.success) {
      stats.value = statsResponse.data;
    }

    if (projectsResponse.success) {
      recentProjects.value = projectsResponse.data.slice(0, 5);
    }
  } catch (error) {
    console.error("Failed to load stats:", error);
  }
};

onMounted(() => {
  loadStats();
});
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 0 auto;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.stat-icon {
  font-size: 36px;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(31, 95, 139, 0.1);
  border-radius: 12px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #1f2a37;
}

.stat-label {
  font-size: 14px;
  color: #5b6b7c;
  margin-top: 4px;
}

.recent-section {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.recent-section h3 {
  margin: 0 0 20px 0;
  font-size: 16px;
  color: #1f2a37;
}

.project-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.project-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: #f8fafc;
  border-radius: 8px;
}

.project-name {
  font-weight: 500;
  color: #1f2a37;
}

.project-meta {
  font-size: 13px;
  color: #5b6b7c;
  margin-top: 4px;
}

.project-date {
  font-size: 13px;
  color: #94a3b8;
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: #5b6b7c;
}

.empty-state button {
  margin-top: 16px;
}

.btn-primary {
  background: #1f5f8b;
  color: #fff;
  border: none;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #174a6d;
}
</style>