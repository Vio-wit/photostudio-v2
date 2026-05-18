import axios from "./axios";

export const photosApi = {
  async getByProject(projectId, albumId = null) {
    let url = `/api/projects/${projectId}/photos`;
    if (albumId !== null) {
      url += `?album_id=${albumId}`;
    }
    const response = await axios.get(url);
    return response.data;
  },

  async getById(photoId) {
    const response = await axios.get(`/api/photos/${photoId}`);
    return response.data;
  },

  async upload(projectId, formData, onProgress) {
    const response = await axios.post(`/api/projects/${projectId}/photos/upload`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(percent);
        }
      },
    });
    return response.data;
  },

  async update(photoId, data) {
    const response = await axios.put(`/api/photos/${photoId}`, data);
    return response.data;
  },

  async delete(photoId) {
    const response = await axios.delete(`/api/photos/${photoId}`);
    return response.data;
  },

  async batchMove(photoIds, albumId) {
    const response = await axios.post("/api/photos/batch-move", {
      photo_ids: photoIds,
      album_id: albumId,
    });
    return response.data;
  },

  async batchDelete(photoIds) {
    const response = await axios.post("/api/photos/batch-delete", {
      photo_ids: photoIds,
    });
    return response.data;
  },
};