import axios from "./axios";

export const bookingsApi = {
  async getAll(endpoint = "") {
    const url = endpoint === "my" ? "/api/bookings/my" : "/api/bookings";
    const response = await axios.get(url);
    return response.data;
  },

  async getById(bookingId) {
    const response = await axios.get(`/api/bookings/${bookingId}`);
    return response.data;
  },

  async create(data) {
    const response = await axios.post("/api/bookings", data);
    return response.data;
  },

  async update(bookingId, data) {
    const response = await axios.put(`/api/bookings/${bookingId}`, data);
    return response.data;
  },

  async approve(bookingId) {
    const response = await axios.post(`/api/bookings/${bookingId}/approve`);
    return response.data;
  },

  async reject(bookingId) {
    const response = await axios.post(`/api/bookings/${bookingId}/reject`);
    return response.data;
  },

  async complete(bookingId) {
    const response = await axios.post(`/api/bookings/${bookingId}/complete`);
    return response.data;
  },

  async cancel(bookingId) {
    const response = await axios.post(`/api/bookings/${bookingId}/cancel`);
    return response.data;
  },
};