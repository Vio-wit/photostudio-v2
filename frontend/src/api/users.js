import axios from "./axios";

export const usersApi = {
  async getAll() {
    const response = await axios.get("/api/users");
    return response.data;
  },

  async getById(userId) {
    const response = await axios.get(`/api/users/${userId}`);
    return response.data;
  },

  async create(data) {
    const response = await axios.post("/api/users", data);
    return response.data;
  },

  async update(userId, data) {
    const response = await axios.put(`/api/users/${userId}`, data);
    return response.data;
  },

  async delete(userId) {
    const response = await axios.delete(`/api/users/${userId}`);
    return response.data;
  },

  async getPhotographers() {
    const response = await axios.get("/api/users/photographers");
    return response.data;
  },

  async getUsers() {
    return this.getAll();
  },

  async getUser(userId) {
    return this.getById(userId);
  },

  async createUser(data) {
    return this.create(data);
  },

  async updateUser(userId, data) {
    return this.update(userId, data);
  },

  async deleteUser(userId) {
    return this.delete(userId);
  },
};
