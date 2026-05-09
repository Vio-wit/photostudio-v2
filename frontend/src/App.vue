<template>
  <router-view />
  <LogPanel />
</template>

<script setup>
import { onMounted } from "vue";
import { useAuthStore } from "./stores/auth";
import LogPanel from "./components/LogPanel.vue";

const authStore = useAuthStore();

onMounted(async () => {
  const token = localStorage.getItem("photostudio_token");
  if (token) {
    await authStore.fetchUser();
  }
});
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
  background: #f3f4f6;
}
</style>
