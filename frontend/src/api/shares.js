import axios from "./axios";

export const sharesApi = {
  async create(data) {
    const response = await axios.post("/api/shares", data);
    return response.data;
  },

  async getMine() {
    const response = await axios.get("/api/shares/mine");
    return response.data;
  },

  async getReceived() {
    const response = await axios.get("/api/shares/received");
    return response.data;
  },

  async delete(shareId) {
    const response = await axios.delete(`/api/shares/${shareId}`);
    return response.data;
  },
};