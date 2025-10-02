import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
});

// Add token to requests if available
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Auth API
export const auth = {
  async register(userData) {
    const response = await api.post('/auth/register', userData);
    return response.data;
  },

  async login(username, password) {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);

    const response = await api.post('/auth/token', formData);
    return response.data;
  },

  async getCurrentUser() {
    const response = await api.get('/auth/me');
    return response.data;
  },

  async updateProfile(userData) {
    const response = await api.put('/auth/profile', userData);
    return response.data;
  }
};

// Video API
export const videos = {
  async getAll(skip = 0, limit = 100) {
    const response = await api.get(`/videos?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  async getMyVideos(skip = 0, limit = 100) {
    const response = await api.get(`/videos/my-videos?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  async getById(id) {
    const response = await api.get(`/videos/${id}`);
    return response.data;
  },

  async upload(formData, onProgress = null) {
    const response = await api.post('/videos/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      onUploadProgress: onProgress ? (progressEvent) => {
        const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        onProgress(percentCompleted);
      } : undefined
    });
    return response.data;
  },

  async update(id, data) {
    const response = await api.put(`/videos/${id}`, data);
    return response.data;
  },

  async delete(id) {
    const response = await api.delete(`/videos/${id}`);
    return response.data;
  },

  async recordView(id, watchTime = 0) {
    const response = await api.post(`/videos/${id}/view`, { watch_time: watchTime });
    return response.data;
  },

  getStreamUrl(id) {
    return `${API_BASE.replace('/api', '')}/api/stream/${id}`;
  },

  getThumbnailUrl(filename) {
    if (!filename) return null;
    return `${API_BASE.replace('/api', '')}/api/thumbnails/${filename}`;
  }
};