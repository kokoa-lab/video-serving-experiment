<script>
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { authStore, isAuthenticated, user } from '../stores/auth.js';
  import '../app.css';

  onMount(() => {
    authStore.checkAuth();
  });

  function handleLogout() {
    authStore.logout();
  }
</script>

<div class="app">
  <header>
    <nav class="navbar">
      <div class="nav-brand">
        <a href="/">Video Platform</a>
      </div>

      <div class="nav-links">
        <a href="/" class:active={$page.url.pathname === '/'}>Home</a>

        {#if $isAuthenticated}
          <a href="/upload" class:active={$page.url.pathname === '/upload'}>Upload</a>
          <a href="/my-videos" class:active={$page.url.pathname === '/my-videos'}>My Videos</a>
          <div class="user-menu">
            <span>Welcome, {$user?.username || 'User'}</span>
            <button on:click={handleLogout} class="logout-btn">Logout</button>
          </div>
        {:else}
          <a href="/login" class:active={$page.url.pathname === '/login'}>Login</a>
          <a href="/register" class:active={$page.url.pathname === '/register'}>Register</a>
        {/if}
      </div>
    </nav>
  </header>

  <main>
    <slot />
  </main>
</div>

<style>
  .app {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }

  .navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1rem 2rem;
    background: #1a1a1a;
    color: white;
  }

  .nav-brand a {
    color: #fff;
    text-decoration: none;
    font-size: 1.5rem;
    font-weight: bold;
  }

  .nav-links {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .nav-links a {
    color: #ccc;
    text-decoration: none;
    padding: 0.5rem 1rem;
    border-radius: 4px;
    transition: background-color 0.2s;
  }

  .nav-links a:hover,
  .nav-links a.active {
    background: #333;
    color: white;
  }

  .user-menu {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .logout-btn {
    background: #dc3545;
    color: white;
    border: none;
    padding: 0.5rem 1rem;
    border-radius: 4px;
    cursor: pointer;
    transition: background-color 0.2s;
  }

  .logout-btn:hover {
    background: #c82333;
  }

  main {
    flex: 1;
    padding: 2rem;
    max-width: 1200px;
    margin: 0 auto;
    width: 100%;
  }
</style>