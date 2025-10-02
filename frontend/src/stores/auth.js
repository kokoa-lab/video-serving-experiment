import { writable } from 'svelte/store';
import { auth } from '$lib/api.js';

export const user = writable(null);
export const isAuthenticated = writable(false);
export const isLoading = writable(false);

export const authStore = {
  async login(username, password) {
    isLoading.set(true);
    try {
      const response = await auth.login(username, password);
      localStorage.setItem('access_token', response.access_token);

      const userInfo = await auth.getCurrentUser();
      user.set(userInfo);
      isAuthenticated.set(true);

      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Login failed' };
    } finally {
      isLoading.set(false);
    }
  },

  async register(userData) {
    isLoading.set(true);
    try {
      await auth.register(userData);
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Registration failed' };
    } finally {
      isLoading.set(false);
    }
  },

  async logout() {
    localStorage.removeItem('access_token');
    user.set(null);
    isAuthenticated.set(false);
  },

  async checkAuth() {
    const token = localStorage.getItem('access_token');
    if (!token) return;

    try {
      const userInfo = await auth.getCurrentUser();
      user.set(userInfo);
      isAuthenticated.set(true);
    } catch (error) {
      localStorage.removeItem('access_token');
    }
  }
};