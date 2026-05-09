﻿﻿﻿﻿﻿﻿﻿﻿﻿<template>
  <main class="login-page">
    <section class="card">
      <h1>PhotoStudio v2 登录</h1>
      <p class="hint">账号登录与相册密钥访问入口</p>

      <div class="grid">
        <form class="panel" @submit.prevent="handleLogin">
          <h2>账号登录</h2>
          <label>
            用户名
            <input v-model="username" type="text" placeholder="admin" :disabled="authStore.loading" />
          </label>
          <label>
            密码
            <input v-model="password" type="password" placeholder="******" :disabled="authStore.loading" />
          </label>
          <button type="submit" :disabled="authStore.loading">
            {{ authStore.loading ? "登录中..." : "登录" }}
          </button>
          <div v-if="authStore.error" class="error-msg">{{ authStore.error }}</div>
        </form>

        <form class="panel" @submit.prevent="handleAccessWithKey">
          <h2>密钥访问</h2>
          <label>
            相册密钥
            <input v-model="keyInput" type="text" placeholder="请输入相册密钥" :disabled="accessingKey" />
          </label>
          <button type="submit" :disabled="accessingKey">
            {{ accessingKey ? "访问中..." : "访问相册" }}
          </button>
          <div v-if="keyError" class="error-msg">{{ keyError }}</div>
        </form>
      </div>
    </section>
  </main>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";
import { publicApi } from "../api/public";

const router = useRouter();
const authStore = useAuthStore();

const username = ref("admin");
const password = ref("admin123");
const keyInput = ref("");
const accessingKey = ref(false);
const keyError = ref(null);

async function handleLogin() {
  if (!username.value || !password.value) {
    authStore.error = "请输入用户名和密码";
    return;
  }

  const success = await authStore.login(username.value, password.value);
  if (success) {
    router.push("/admin/dashboard");
  }
}

async function handleAccessWithKey() {
  const key = keyInput.value.trim();
  if (!key) {
    keyError.value = "请输入相册密钥";
    return;
  }
  accessingKey.value = true;
  keyError.value = null;

  try {
    const result = await publicApi.accessAlbumWithKey(key);
    if (result.success) {
      router.push(`/customer/gallery/${key}`);
    } else {
      keyError.value = result.detail || result.message || "访问失败";
    }
  } catch (err) {
    keyError.value =
      err.userMessage ||
      err.response?.data?.detail ||
      err.response?.data?.message ||
      err.message ||
      "网络错误";
  } finally {
    accessingKey.value = false;
  }
}
</script>

<style scoped>
* { box-sizing: border-box; }
.login-page {
  min-height: 100vh;
  margin: 0;
  padding: 40px 20px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #f4f1e8, #e4eef6);
  font-family: "Segoe UI", sans-serif;
}
.card {
  width: min(980px, 100%);
  background: #ffffff;
  border: 1px solid #d9e1e8;
  border-radius: 16px;
  padding: 28px;
}
h1 { margin: 0 0 8px; font-size: 28px; color: #1f2937; }
.hint { margin: 0 0 22px; color: #4f6577; }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }
.panel { border: 1px solid #dbe3ea; border-radius: 12px; padding: 16px; display: grid; gap: 10px; }
.panel h2 { margin: 0 0 4px; font-size: 18px; color: #1f2937; }
label { display: grid; gap: 6px; font-size: 14px; color: #314656; }
input {
  border: 1px solid #c3d0db; border-radius: 8px; padding: 10px 12px; font-size: 14px;
  outline: none; transition: border-color 0.2s;
}
input:focus { border-color: #1f5f8b; }
button {
  margin-top: 6px; background: #1f5f8b; color: #fff; border: 0;
  border-radius: 8px; padding: 10px 12px; cursor: pointer; font-size: 14px;
}
.error-msg { margin-top: 8px; font-size: 13px; color: #b91c1c; }
@media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
</style>
