<script>
  import { createEventDispatcher, onMount } from 'svelte';
  import { videos } from '$lib/api.js';

  export let videoList = [];
  export let hasMore = true;
  export let isLoading = false;
  export let showActions = false;

  const dispatch = createEventDispatcher();
  let container;
  let observer;

  onMount(() => {
    // Intersection Observer for infinite scroll
    observer = new IntersectionObserver((entries) => {
      if (entries[0].isIntersecting && hasMore && !isLoading) {
        dispatch('loadMore');
      }
    }, {
      threshold: 0.1,
      rootMargin: '100px'
    });

    return () => {
      if (observer) observer.disconnect();
    };
  });

  $: if (container && observer && hasMore) {
    const sentinel = container.querySelector('.scroll-sentinel');
    if (sentinel) {
      observer.observe(sentinel);
    }
  }

  function formatFileSize(bytes) {
    if (!bytes) return 'Unknown';
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i];
  }

  function formatDuration(seconds) {
    if (!seconds) return 'Unknown';
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  }

  function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString();
  }

  function handleDelete(video) {
    dispatch('delete', video);
  }
</script>

<div class="video-grid-container" bind:this={container}>
  <div class="video-grid">
    {#each videoList as video (video.id)}
      <div class="video-card">
        <div class="video-thumbnail">
          {#if video.thumbnail_path}
            <img
              src={videos.getThumbnailUrl(video.thumbnail_path)}
              alt={video.title}
              loading="lazy"
            />
            <div class="play-overlay">
              <svg width="60" height="60" fill="white" viewBox="0 0 16 16">
                <path d="m11.596 8.697-6.363 3.692c-.54.313-1.233-.066-1.233-.697V4.308c0-.63.692-1.01 1.233-.696l6.363 3.692a.802.802 0 0 1 0 1.393z"/>
              </svg>
            </div>
          {:else}
            <div class="thumbnail-placeholder">
              <svg width="60" height="60" fill="currentColor" viewBox="0 0 16 16">
                <path d="m11.596 8.697-6.363 3.692c-.54.313-1.233-.066-1.233-.697V4.308c0-.63.692-1.01 1.233-.696l6.363 3.692a.802.802 0 0 1 0 1.393z"/>
              </svg>
            </div>
          {/if}
        </div>

        <div class="video-info">
          <h3 class="video-title">
            <a href="/video/{video.id}">{video.title}</a>
          </h3>

          <div class="video-meta">
            <span>{video.views} views</span>
            <span>• {formatDate(video.created_at)}</span>
            {#if video.duration}
              <span>• {formatDuration(video.duration)}</span>
            {/if}
            {#if video.file_size}
              <span>• {formatFileSize(video.file_size)}</span>
            {/if}
          </div>

          {#if video.description}
            <p class="video-description">{video.description}</p>
          {/if}

          <div class="video-actions">
            <a href="/video/{video.id}" class="btn btn-primary">Watch</a>
            {#if showActions}
              <button
                on:click={() => handleDelete(video)}
                class="btn btn-danger"
              >
                Delete
              </button>
            {/if}
          </div>
        </div>
      </div>
    {/each}
  </div>

  {#if hasMore}
    <div class="scroll-sentinel">
      {#if isLoading}
        <div class="loading">
          <div class="spinner"></div>
          <p>Loading more videos...</p>
        </div>
      {/if}
    </div>
  {:else if videoList.length > 0}
    <div class="end-message">
      <p>No more videos to load</p>
    </div>
  {/if}
</div>

<style>
  .video-grid-container {
    max-width: 1200px;
    margin: 0 auto;
  }

  .video-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 2rem;
    margin-top: 2rem;
  }

  .video-card {
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    overflow: hidden;
    transition: transform 0.2s;
  }

  .video-card:hover {
    transform: translateY(-2px);
  }

  .video-thumbnail {
    height: 200px;
    background: #f0f0f0;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #666;
    position: relative;
    overflow: hidden;
  }

  .video-thumbnail img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .play-overlay {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background: rgba(0, 0, 0, 0.7);
    border-radius: 50%;
    width: 80px;
    height: 80px;
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0.8;
    transition: opacity 0.3s ease;
  }

  .video-card:hover .play-overlay {
    opacity: 1;
  }

  .thumbnail-placeholder {
    text-align: center;
  }

  .video-info {
    padding: 1rem;
  }

  .video-title {
    font-size: 1.1rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
    color: #333;
  }

  .video-title a {
    color: inherit;
    text-decoration: none;
  }

  .video-title a:hover {
    color: #007bff;
  }

  .video-meta {
    color: #666;
    font-size: 0.9rem;
    margin-bottom: 0.5rem;
  }

  .video-description {
    color: #777;
    font-size: 0.9rem;
    line-height: 1.4;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .video-actions {
    display: flex;
    gap: 0.5rem;
    margin-top: 1rem;
  }

  .video-actions .btn {
    flex: 1;
    font-size: 0.9rem;
    padding: 0.5rem 1rem;
  }

  .btn-primary {
    background: #28a745;
  }

  .btn-primary:hover {
    background: #218838;
  }

  .scroll-sentinel {
    height: 100px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .loading {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1rem;
  }

  .spinner {
    border: 4px solid #f3f3f3;
    border-top: 4px solid #007bff;
    border-radius: 50%;
    width: 40px;
    height: 40px;
    animation: spin 1s linear infinite;
  }

  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }

  .end-message {
    text-align: center;
    padding: 2rem;
    color: #666;
  }

  @media (max-width: 768px) {
    .video-grid {
      grid-template-columns: 1fr;
      gap: 1rem;
    }

    .video-actions {
      flex-direction: column;
    }

    .video-actions .btn {
      flex: none;
    }
  }
</style>