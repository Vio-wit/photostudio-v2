<template>
  <div class="layout">
    <Sidebar />
    <div class="main-content">
      <Header />
      <div class="content-area">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import Sidebar from "./Sidebar.vue";
import Header from "./Header.vue";
</script>

<style scoped>
.layout {
  display: flex;
  min-height: 100vh;
  background: var(--bg-page);
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  margin-left: 220px;
}

.content-area {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
}

@media (max-width: 900px) {
  .main-content {
    margin-left: 0;
  }
}
</style>
