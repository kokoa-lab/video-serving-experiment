<script>
  import { goto } from '$app/navigation';
  import { authStore, isAuthenticated } from '../../stores/auth.js';

  let username = '';
  let password = '';
  let error = '';
  let isSubmitting = false;

  // Redirect if already authenticated
  $: if ($isAuthenticated) {
    goto('/');
  }

  async function handleSubmit() {
    if (isSubmitting) return;

    error = '';
    isSubmitting = true;

    const result = await authStore.login(username, password);

    if (result.success) {
      goto('/');
    } else {
      error = result.error;
    }

    isSubmitting = false;
  }
</script>

<svelte:head>
  <title>Login - Video Platform</title>
</svelte:head>

<div class="form-container">
  <h2>Login</h2>

  {#if error}
    <div class="alert alert-error">
      {error}
    </div>
  {/if}

  <form on:submit|preventDefault={handleSubmit}>
    <div class="form-group">
      <label for="username">Username</label>
      <input
        id="username"
        type="text"
        bind:value={username}
        required
        disabled={isSubmitting}
      />
    </div>

    <div class="form-group">
      <label for="password">Password</label>
      <input
        id="password"
        type="password"
        bind:value={password}
        required
        disabled={isSubmitting}
      />
    </div>

    <button type="submit" class="btn" disabled={isSubmitting}>
      {isSubmitting ? 'Logging in...' : 'Login'}
    </button>
  </form>

  <p style="margin-top: 1rem; text-align: center;">
    Don't have an account? <a href="/register">Register here</a>
  </p>
</div>