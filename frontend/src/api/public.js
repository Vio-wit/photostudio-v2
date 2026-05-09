import apiClient from "./axios";

export const publicApi = {
  async accessAlbumWithKey(key) {
    const response = await apiClient.post("/api/public/album/access", { key });
    return response.data;
  },

  async getPublicAlbum(key) {
    const response = await apiClient.get(`/api/public/album/${key}`);
    return response.data;
  },

  async getPublicAlbumPhotos(key) {
    const response = await apiClient.get(`/api/public/album/${key}/photos`);
    return response.data;
  },

  async getPublicAlbumSelections(key) {
    const response = await apiClient.get(`/api/public/album/${key}/selections`);
    return response.data;
  },

  async savePhotoSelection(photoId, selectionData) {
    const response = await apiClient.post(`/api/public/photos/${photoId}/selection`, selectionData);
    return response.data;
  },

  async getPublicAlbumSummary(key) {
    const response = await apiClient.get(`/api/public/album/${key}/summary`);
    return response.data;
  },
};
