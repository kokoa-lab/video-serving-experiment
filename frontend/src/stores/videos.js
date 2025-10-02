import { writable } from 'svelte/store';
import { videos } from '$lib/api.js';

export const videoList = writable([]);
export const myVideos = writable([]);
export const currentVideo = writable(null);
export const isLoading = writable(false);

// Pagination states
export const videoPagination = writable({
  skip: 0,
  limit: 12,
  hasMore: true,
  total: 0
});

export const myVideosPagination = writable({
  skip: 0,
  limit: 12,
  hasMore: true,
  total: 0
});

export const videoStore = {
  async loadVideos(append = false) {
    isLoading.set(true);
    try {
      const pagination = await new Promise(resolve => {
        videoPagination.subscribe(value => resolve(value))();
      });

      const data = await videos.getAll(pagination.skip, pagination.limit);

      if (append) {
        videoList.update(existing => [...existing, ...data]);
      } else {
        videoList.set(data);
      }

      // Update pagination
      videoPagination.update(p => ({
        ...p,
        skip: p.skip + data.length,
        hasMore: data.length === p.limit,
        total: p.total + data.length
      }));

      return data;
    } catch (error) {
      console.error('Failed to load videos:', error);
      return [];
    } finally {
      isLoading.set(false);
    }
  },

  async loadMoreVideos() {
    return this.loadVideos(true);
  },

  async loadMyVideos(append = false) {
    isLoading.set(true);
    try {
      const pagination = await new Promise(resolve => {
        myVideosPagination.subscribe(value => resolve(value))();
      });

      const data = await videos.getMyVideos(pagination.skip, pagination.limit);

      if (append) {
        myVideos.update(existing => [...existing, ...data]);
      } else {
        myVideos.set(data);
      }

      // Update pagination
      myVideosPagination.update(p => ({
        ...p,
        skip: p.skip + data.length,
        hasMore: data.length === p.limit,
        total: p.total + data.length
      }));

      return data;
    } catch (error) {
      console.error('Failed to load my videos:', error);
      return [];
    } finally {
      isLoading.set(false);
    }
  },

  async loadMoreMyVideos() {
    return this.loadMyVideos(true);
  },

  async loadVideo(id) {
    isLoading.set(true);
    try {
      const data = await videos.getById(id);
      currentVideo.set(data);
      return data;
    } catch (error) {
      console.error('Failed to load video:', error);
      return null;
    } finally {
      isLoading.set(false);
    }
  },

  async uploadVideo(formData, onProgress = null) {
    isLoading.set(true);
    try {
      const data = await videos.upload(formData, onProgress);

      // Add to the beginning of video lists
      myVideos.update(existing => [data, ...existing]);
      videoList.update(existing => [data, ...existing]);

      return { success: true, data };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Upload failed' };
    } finally {
      isLoading.set(false);
    }
  },

  async deleteVideo(id) {
    try {
      await videos.delete(id);

      // Update local state
      myVideos.update(videos => videos.filter(v => v.id !== id));
      videoList.update(videos => videos.filter(v => v.id !== id));

      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Delete failed' };
    }
  },

  resetPagination() {
    videoPagination.set({
      skip: 0,
      limit: 12,
      hasMore: true,
      total: 0
    });
    myVideosPagination.set({
      skip: 0,
      limit: 12,
      hasMore: true,
      total: 0
    });
    videoList.set([]);
    myVideos.set([]);
  }
};