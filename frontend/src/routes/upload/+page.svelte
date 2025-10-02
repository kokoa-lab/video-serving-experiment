<script>
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';
  import { isAuthenticated } from '../../stores/auth.js';
  import { videoStore } from '../../stores/videos.js';

  let title = '';
  let description = '';
  let file = null;
  let error = '';
  let success = '';
  let isSubmitting = false;
  let uploadProgress = 0;
  let showProgress = false;

  onMount(() => {
    if (!$isAuthenticated) {
      goto('/login');
    }
  });

  function handleFileChange(event) {
    const selectedFile = event.target.files[0];
    if (selectedFile) {
      // Basic video file validation
      if (!selectedFile.type.startsWith('video/')) {
        error = 'Please select a valid video file';
        return;
      }

      // Size validation (1GB limit)
      if (selectedFile.size > 1024 * 1024 * 1024) {
        error = 'File size must be less than 1GB';
        return;
      }

      file = selectedFile;
      error = '';
    }
  }

  async function handleSubmit() {
    if (isSubmitting) return;

    error = '';
    success = '';

    if (!title || !file) {
      error = 'Please fill in all required fields';
      return;
    }

    isSubmitting = true;
    showProgress = true;
    uploadProgress = 0;

    const formData = new FormData();
    formData.append('title', title);
    formData.append('description', description);
    formData.append('file', file);

    const result = await videoStore.uploadVideo(formData, (progress) => {
      uploadProgress = progress;
    });

    if (result.success) {
      uploadProgress = 100;
      success = 'Video uploaded successfully! Processing thumbnail...';

      // Reset form
      title = '';
      description = '';
      file = null;

      // Reset file input
      const fileInput = document.getElementById('file');
      if (fileInput) fileInput.value = '';

      setTimeout(() => {
        goto('/my-videos');
      }, 2000);
    } else {
      error = result.error;
      showProgress = false;
    }

    isSubmitting = false;
  }
</script>

<svelte:head>
  <title>Upload Video - Video Platform</title>
</svelte:head>

{#if $isAuthenticated}
  <div class="upload-container">
    <h1>Upload Video</h1>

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

    <form on:submit|preventDefault={handleSubmit} class="upload-form">
      <div class="form-group">
        <label for="title">Video Title *</label>
        <input
          id="title"
          type="text"
          bind:value={title}
          required
          disabled={isSubmitting}
          placeholder="Enter video title"
        />
      </div>

      <div class="form-group">
        <label for="description">Description</label>
        <textarea
          id="description"
          bind:value={description}
          disabled={isSubmitting}
          placeholder="Enter video description (optional)"
          rows="4"
        ></textarea>
      </div>

      <div class="form-group">
        <label for="file">Video File *</label>
        <input
          id="file"
          type="file"
          accept="video/*"
          on:change={handleFileChange}
          required
          disabled={isSubmitting}
        />
        <small>Max file size: 1GB. Supported formats: MP4, AVI, MOV, etc.</small>
      </div>

      {#if file}
        <div class="file-info">
          <h3>Selected File:</h3>
          <p><strong>Name:</strong> {file.name}</p>
          <p><strong>Size:</strong> {(file.size / 1024 / 1024).toFixed(2)} MB</p>
          <p><strong>Type:</strong> {file.type}</p>
        </div>
      {/if}

      {#if showProgress}
        <div class="upload-progress">
          <div class="progress-bar">
            <div class="progress-fill" style="width: {uploadProgress}%"></div>
          </div>
          <div class="progress-text">
            <span>{uploadProgress}% uploaded</span>
            {#if uploadProgress === 100}
              <span>Processing video...</span>
            {/if}
          </div>
        </div>
      {/if}

      <div class="form-actions">
        <button type="submit" class="btn" disabled={isSubmitting || !file}>
          {isSubmitting ? (uploadProgress > 0 ? `Uploading... ${uploadProgress}%` : 'Preparing...') : 'Upload Video'}
        </button>

        <a href="/my-videos" class="btn btn-secondary" class:disabled={isSubmitting}>Cancel</a>
      </div>
    </form>
  </div>
{/if}

<style>
  .upload-container {
    max-width: 600px;
    margin: 0 auto;
  }

  .upload-form {
    background: white;
    padding: 2rem;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  }

  .form-group small {
    display: block;
    color: #666;
    font-size: 0.8rem;
    margin-top: 0.25rem;
  }

  .file-info {
    background: #f8f9fa;
    border: 1px solid #e9ecef;
    border-radius: 4px;
    padding: 1rem;
    margin-bottom: 1rem;
  }

  .file-info h3 {
    margin: 0 0 0.5rem 0;
    color: #495057;
    font-size: 1rem;
  }

  .file-info p {
    margin: 0.25rem 0;
    color: #6c757d;
    font-size: 0.9rem;
  }

  .form-actions {
    display: flex;
    gap: 1rem;
    margin-top: 2rem;
  }

  .form-actions .btn {
    flex: 1;
  }

  input[type="file"] {
    border: 2px dashed #dee2e6;
    padding: 1rem;
    text-align: center;
    cursor: pointer;
  }

  input[type="file"]:hover {
    border-color: #007bff;
  }

  .upload-progress {
    margin: 1.5rem 0;
    padding: 1rem;
    background: #f8f9fa;
    border-radius: 8px;
    border: 1px solid #e9ecef;
  }

  .progress-bar {
    width: 100%;
    height: 8px;
    background: #e9ecef;
    border-radius: 4px;
    overflow: hidden;
    margin-bottom: 0.5rem;
  }

  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #007bff, #0056b3);
    border-radius: 4px;
    transition: width 0.3s ease;
  }

  .progress-text {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.9rem;
    color: #495057;
  }

  .disabled {
    pointer-events: none;
    opacity: 0.6;
  }
</style>