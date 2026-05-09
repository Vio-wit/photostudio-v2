import apiClient from "./axios";

export const debugApi = {
  async getLogs(lines = 80) {
    const response = await apiClient.get(`/api/debug/logs?lines=${lines}`);
    return response.data;
  },
};

