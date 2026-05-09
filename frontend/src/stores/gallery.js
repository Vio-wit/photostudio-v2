import { defineStore } from "pinia";
import { ref } from "vue";
import { publicApi } from "../api/public";

export const useGalleryStore = defineStore("gallery", () => {
  const albumKey = ref("");
  const album = ref(null);
  const photos = ref([]);
  const selections = ref([]);
  const summary = ref(null);
  const visitorName = ref("");
  const loading = ref(false);
  const error = ref(null);

  async function loadAlbum(key) {
    albumKey.value = key;
    loading.value = true;
    error.value = null;
    try {
      const [albumResult, photosResult, selectionsResult, summaryResult] =
        await Promise.all([
          publicApi.getPublicAlbum(key),
          publicApi.getPublicAlbumPhotos(key),
          publicApi.getPublicAlbumSelections(key),
          publicApi.getPublicAlbumSummary(key),
        ]);

      if (albumResult.success) album.value = albumResult.data;
      if (photosResult.success) photos.value = photosResult.data;
      if (selectionsResult.success) selections.value = selectionsResult.data;
      if (summaryResult.success) summary.value = summaryResult.data;
    } catch (err) {
      error.value =
        err.response?.data?.detail ||
        err.response?.data?.message ||
        err.message ||
        "加载相册失败";
    } finally {
      loading.value = false;
    }
  }

  async function saveSelection(photoId, selectionData) {
    try {
      const result = await publicApi.savePhotoSelection(photoId, {
        key: albumKey.value,
        visitor_name: visitorName.value,
        ...selectionData,
      });

      if (result.success) {
        // 更新本地的 selections
        const existingIndex = selections.value.findIndex(
          (s) => s.photo_id === photoId
        );
        if (existingIndex >= 0) {
          selections.value[existingIndex] = result.data;
        } else {
          selections.value.push(result.data);
        }

        // 更新 summary
        const summaryResult = await publicApi.getPublicAlbumSummary(
          albumKey.value
        );
        if (summaryResult.success) summary.value = summaryResult.data;

        return true;
      }
      return false;
    } catch (err) {
      error.value =
        err.response?.data?.detail ||
        err.response?.data?.message ||
        err.message ||
        "保存选片失败";
      return false;
    }
  }

  function getSelectionForPhoto(photoId) {
    return selections.value.find((s) => s.photo_id === photoId);
  }

  function clearGallery() {
    albumKey.value = "";
    album.value = null;
    photos.value = [];
    selections.value = [];
    summary.value = null;
    visitorName.value = "";
    error.value = null;
  }

  return {
    albumKey,
    album,
    photos,
    selections,
    summary,
    visitorName,
    loading,
    error,
    loadAlbum,
    saveSelection,
    getSelectionForPhoto,
    clearGallery,
  };
});
