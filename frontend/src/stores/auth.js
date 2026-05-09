import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { authApi } from "../api/auth";

export const useAuthStore = defineStore("auth", () => {
  const token = ref(localStorage.getItem("photostudio_token") || "");
  const user = ref(null);
  const loading = ref(false);
  const error = ref(null);

  const isAuthenticated = computed(() => !!token.value);

  async function login(username, password) {
    loading.value = true;
    error.value = null;
    try {
      const result = await authApi.login(username, password);
      if (result.success) {
        token.value = result.data.access_token;
        localStorage.setItem("photostudio_token", result.data.access_token);
        localStorage.setItem("photostudio_user", JSON.stringify(result.data.user));
        user.value = result.data.user;
        return true;
      } else {
        error.value = result.detail || result.message || "登录失败";
        return false;
      }
    } catch (err) {
      error.value =
        err.userMessage ||
        err.response?.data?.detail ||
        err.response?.data?.message ||
        err.message ||
        "网络错误";
      return false;
    } finally {
      loading.value = false;
    }
  }

  async function fetchUser() {
    if (!token.value) return;
    loading.value = true;
    error.value = null;
    try {
      const result = await authApi.getMe();
      if (result.success) {
        user.value = result.data;
      } else {
        logout();
      }
    } catch (err) {
      logout();
    } finally {
      loading.value = false;
    }
  }

  function logout() {
    token.value = "";
    user.value = null;
    localStorage.removeItem("photostudio_token");
    localStorage.removeItem("photostudio_user");
  }

  return {
    token,
    user,
    loading,
    error,
    isAuthenticated,
    login,
    fetchUser,
    logout,
  };
});
