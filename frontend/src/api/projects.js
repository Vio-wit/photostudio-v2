import apiClient from "./axios";

export const projectsApi = {
  async getStats() {
    const response = await apiClient.get("/api/projects/stats");
    return response.data;
  },

  async getProjects() {
    const response = await apiClient.get("/api/projects");
    return response.data;
  },

  async getProject(id) {
    const response = await apiClient.get(`/api/projects/${id}`);
    return response.data;
  },

  async createProject(data) {
    const response = await apiClient.post("/api/projects", data);
    return response.data;
  },

  async updateProject(id, data) {
    const response = await apiClient.put(`/api/projects/${id}`, data);
    return response.data;
  },

  async deleteProject(id) {
    const response = await apiClient.delete(`/api/projects/${id}`);
    return response.data;
  },

  async getAll() {
    return this.getProjects();
  },

  async getById(id) {
    return this.getProject(id);
  },

  async create(data) {
    return this.createProject(data);
  },

  async update(id, data) {
    return this.updateProject(id, data);
  },

  async delete(id) {
    return this.deleteProject(id);
  },
};
