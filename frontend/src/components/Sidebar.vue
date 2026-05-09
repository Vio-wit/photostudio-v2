<template>
  <aside class="sidebar">
    <div class="logo-section">
      <h1 class="logo">PhotoStudio</h1>
    </div>
    <nav class="nav-menu">
      <ul>
        <li :class="{ active: currentRoute === 'dashboard' }">
          <a @click="navigate('dashboard')">
            <span class="icon">📊</span>
            <span class="text">工作台</span>
          </a>
        </li>
        <li :class="{ active: currentRoute === 'projects' }">
          <a @click="navigate('projects')">
            <span class="icon">📁</span>
            <span class="text">我的项目</span>
          </a>
        </li>
        <li :class="{ active: currentRoute === 'photos' }">
          <a @click="navigate('photos')">
            <span class="icon">🖼️</span>
            <span class="text">照片管理</span>
          </a>
        </li>
        <li :class="{ active: currentRoute === 'albums' }">
          <a @click="navigate('albums')">
            <span class="icon">📷</span>
            <span class="text">相册管理</span>
          </a>
        </li>
        <li :class="{ active: currentRoute === 'shares' }">
          <a @click="navigate('shares')">
            <span class="icon">🔗</span>
            <span class="text">分享管理</span>
          </a>
        </li>
        <li :class="{ active: currentRoute === 'packages' }">
          <a @click="navigate('packages')">
            <span class="icon">🎁</span>
            <span class="text">套餐管理</span>
          </a>
        </li>
        <li :class="{ active: currentRoute === 'bookings' }">
          <a @click="navigate('bookings')">
            <span class="icon">📅</span>
            <span class="text">预约管理</span>
          </a>
        </li>
        <li v-if="isAdmin" :class="{ active: currentRoute === 'users' }">
          <a @click="navigate('users')">
            <span class="icon">👥</span>
            <span class="text">用户管理</span>
          </a>
        </li>
      </ul>
    </nav>
    <div class="logout-section">
      <a @click="handleLogout">
        <span class="icon">🚪</span>
        <span class="text">退出登录</span>
      </a>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const router = useRouter();
const authStore = useAuthStore();

const currentRoute = ref("dashboard");

const isAdmin = computed(() => {
  return authStore.user?.role === "admin";
});

const navigate = (route) => {
  currentRoute.value = route;
  router.push(`/admin/${route}`);
};

const handleLogout = () => {
  authStore.logout();
  router.push("/login");
};

const updateRoute = () => {
  const path = router.currentRoute.value.path;
  if (path.startsWith("/admin/")) {
    currentRoute.value = path.split("/")[2] || "dashboard";
  }
};

onMounted(() => {
  updateRoute();
  router.afterEach(updateRoute);
});

onUnmounted(() => {
  router.afterEach(() => {});
});
</script>

<style scoped>
.sidebar {
  width: 220px;
  background: #1f2a37;
  color: #fff;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  position: fixed;
  left: 0;
  top: 0;
}

.logo-section {
  padding: 20px;
  border-bottom: 1px solid #334155;
}

.logo {
  font-size: 20px;
  font-weight: bold;
  color: #fff;
  margin: 0;
}

.nav-menu {
  flex: 1;
  padding: 10px 0;
}

.nav-menu ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav-menu li {
  margin: 4px 8px;
  border-radius: 8px;
}

.nav-menu li.active {
  background: rgba(31, 95, 139, 0.3);
}

.nav-menu a {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  color: #e2e8f0;
  text-decoration: none;
  font-size: 14px;
  transition: background 0.2s;
}

.nav-menu a:hover {
  background: rgba(255, 255, 255, 0.05);
}

.nav-menu li.active a {
  color: #fff;
}

.icon {
  margin-right: 10px;
  font-size: 16px;
}

.logout-section {
  padding: 10px 0;
  border-top: 1px solid #334155;
}

.logout-section a {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  color: #94a3b8;
  text-decoration: none;
  font-size: 14px;
  margin: 0 8px;
  border-radius: 8px;
}

.logout-section a:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #fff;
}
</style>