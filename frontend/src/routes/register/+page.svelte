<script>
  import { goto } from '$app/navigation';
  import { authStore, isAuthenticated } from '../../stores/auth.js';

  let username = '';
  let email = '';
  let password = '';
  let fullName = '';
  let confirmPassword = '';
  let error = '';
  let success = '';
  let isSubmitting = false;

  // Redirect if already authenticated
  $: if ($isAuthenticated) {
    goto('/');
  }

  async function handleSubmit() {
    if (isSubmitting) return;

    error = '';
    success = '';

    // Validation
    if (password !== confirmPassword) {
      error = 'Passwords do not match';
      return;
    }

    if (password.length < 6) {
      error = 'Password must be at least 6 characters';
      return;
    }

    isSubmitting = true;

    const userData = {
      username,
      email,
      password,
      full_name: fullName || null
    };

    const result = await authStore.register(userData);

    if (result.success) {
      success = 'Registration successful! Please log in.';
      setTimeout(() => {
        goto('/login');
      }, 2000);
    } else {
      error = result.error;
    }

    isSubmitting = false;
  }
</script>

<svelte:head>
  <title>Register - Video Platform</title>
</svelte:head>

<div class="form-container">
  <h2>Register</h2>

  {#if error}
    <div class="alert alert-error">
      {error}
    </div>
  {/if}

  {#if success}
    <div class="alert alert-success">
      {success}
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
      <label for="email">Email</label>
      <input
        id="email"
        type="email"
        bind:value={email}
        required
        disabled={isSubmitting}
      />
    </div>

    <div class="form-group">
      <label for="fullName">Full Name (Optional)</label>
      <input
        id="fullName"
        type="text"
        bind:value={fullName}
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

    <div class="form-group">
      <label for="confirmPassword">Confirm Password</label>
      <input
        id="confirmPassword"
        type="password"
        bind:value={confirmPassword}
        required
        disabled={isSubmitting}
      />
    </div>

    <button type="submit" class="btn" disabled={isSubmitting}>
      {isSubmitting ? 'Registering...' : 'Register'}
    </button>
  </form>

  <p style="margin-top: 1rem; text-align: center;">
    Already have an account? <a href="/login">Login here</a>
  </p>
</div>