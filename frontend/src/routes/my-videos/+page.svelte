<script>
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { isAuthenticated } from '../../stores/auth.js';
  import { videoStore, myVideos, isLoading, myVideosPagination } from '../../stores/videos.js';
  import VideoGrid from '../../components/VideoGrid.svelte';

  let hasMore = true;

  onMount(() => {
    if (!$isAuthenticated) {
      goto('/login');
      return;
    }

    videoStore.resetPagination();
    videoStore.loadMyVideos();

    // Subscribe to pagination changes
    const unsubscribe = myVideosPagination.subscribe(pagination => {
      hasMore = pagination.hasMore;
    });

    return unsubscribe;
  });

  function handleLoadMore() {
    if (hasMore && !$isLoading) {
      videoStore.loadMoreMyVideos();
    }
  }

  async function handleDelete(event) {
    const video = event.detail;
    if (!confirm(`Are you sure you want to delete "${video.title}"?`)) {
      return;
    }

    const result = await videoStore.deleteVideo(video.id);
    if (!result.success) {
      alert('Failed to delete video: ' + result.error);
    }
  }
</script>

<svelte:head>
  <title>My Videos - Video Platform</title>
</svelte:head>

{#if $isAuthenticated}
  <div class="my-videos">
    <div class="header">
      <h1>My Videos</h1>
      <a href="/upload" class="btn">Upload New Video</a>
    </div>

    {#if $myVideos.length === 0 && !$isLoading}
      <div class="empty-state">
        <h3>No videos yet</h3>
        <p>You haven't uploaded any videos yet. Start by uploading your first video!</p>
        <a href="/upload" class="btn">Upload Your First Video</a>
      </div>
    {:else}
      <VideoGrid
        videoList={$myVideos}
        {hasMore}
        isLoading={$isLoading}
        showActions={true}
        on:loadMore={handleLoadMore}
        on:delete={handleDelete}
      />
    {/if}
  </div>
{/if}

<style>
  .my-videos {
    max-width: 1200px;
    margin: 0 auto;
  }

  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2rem;
  }

  .header h1 {
    margin: 0;
  }

  .empty-state {
    text-align: center;
    padding: 4rem 2rem;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  }

  .empty-state h3 {
    color: #666;
    margin-bottom: 1rem;
  }

  .empty-state p {
    color: #888;
    margin-bottom: 2rem;
  }

  @media (max-width: 768px) {
    .header {
      flex-direction: column;
      gap: 1rem;
      align-items: stretch;
    }

    .header .btn {
      text-align: center;
    }
  }
</style>