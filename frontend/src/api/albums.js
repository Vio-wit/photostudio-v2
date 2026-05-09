import axios from "./axios";

export const albumsApi = {
  async getByProject(projectId) {
    const response = await axios.get(`/api/projects/${projectId}/albums`);
    return response.data;
  },

  async getById(albumId) {
    const response = await axios.get(`/api/albums/${albumId}`);
    return response.data;
  },

  async create(projectId, data) {
    const response = await axios.post(`/api/projects/${projectId}/albums`, data);
    return response.data;
  },

  async update(albumId, data) {
    const response = await axios.put(`/api/albums/${albumId}`, data);
    return response.data;
  },

  async delete(albumId) {
    const response = await axios.delete(`/api/albums/${albumId}`);
    return response.data;
  },

  async getKeys(albumId) {
    const response = await axios.get(`/api/albums/${albumId}/keys`);
    return response.data;
  },

  async createKey(albumId, data = {}) {
    const response = await axios.post(`/api/albums/${albumId}/keys`, data);
    return response.data;
  },

  async disableKey(keyId) {
    const response = await axios.post(`/api/album-keys/${keyId}/disable`);
    return response.data;
  },

  async resetKey(keyId) {
    const response = await axios.post(`/api/album-keys/${keyId}/reset`);
    return response.data;
  },
};
