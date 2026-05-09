import axios from "./axios";

export const packagesApi = {
  async getAll() {
    const response = await axios.get("/api/packages");
    return response.data;
  },

  async getById(packageId) {
    const response = await axios.get(`/api/packages/${packageId}`);
    return response.data;
  },

  async create(data) {
    const response = await axios.post("/api/packages", data);
    return response.data;
  },

  async update(packageId, data) {
    const response = await axios.put(`/api/packages/${packageId}`, data);
    return response.data;
  },

  async delete(packageId) {
    const response = await axios.delete(`/api/packages/${packageId}`);
    return response.data;
  },
};