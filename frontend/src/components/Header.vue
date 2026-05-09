<template>
  <header class="header">
    <div class="header-content">
      <div class="page-title">
        <h2>{{ pageTitle }}</h2>
      </div>
      <div class="user-info">
        <span class="user-name">{{ authStore.user?.username }}</span>
        <span class="user-role">{{ roleText }}</span>
      </div>
    </div>
  </header>
</template>

<script setup>
import { computed } from "vue";
import { useAuthStore } from "../stores/auth";

const authStore = useAuthStore();

const pageTitle = computed(() => {
  const titles = {
    dashboard: "工作台",
    projects: "我的项目",
    photos: "照片管理",
    albums: "相册管理",
    shares: "分享管理",
    packages: "套餐管理",
    bookings: "预约管理",
    users: "用户管理",
  };
  const path = window.location.pathname;
  const key = path.split("/")[2] || "dashboard";
  return titles[key] || "工作台";
});

const roleText = computed(() => {
  const roles = {
    admin: "管理员",
    owner: "所有者",
    photographer: "摄影师",
    customer: "客户",
  };
  return roles[authStore.user?.role] || "";
});
</script>

<style scoped>
.header {
  background: #fff;
  border-bottom: 1px solid #d7e0e8;
  padding: 12px 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-title h2 {
  margin: 0;
  font-size: 18px;
  color: #1f2a37;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-name {
  font-weight: 500;
  color: #1f2a37;
}

.user-role {
  background: rgba(31, 95, 139, 0.1);
  color: #1f5f8b;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
}
</style>