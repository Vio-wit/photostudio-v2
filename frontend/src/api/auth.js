import apiClient from "./axios";

export const authApi = {
  async login(username, password) {
    const response = await apiClient.post("/api/auth/login", { username, password });
    return response.data;
  },

  async register(userData) {
    const response = await apiClient.post("/api/auth/register", userData);
    return response.data;
  },

  async getMe() {
    const response = await apiClient.get("/api/auth/me");
    return response.data;
  },
};
