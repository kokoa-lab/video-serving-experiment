<script>
  import { onMount } from 'svelte';
  import { videoStore, videoList, isLoading, videoPagination } from '../stores/videos.js';
  import VideoGrid from '../components/VideoGrid.svelte';

  let hasMore = true;

  onMount(() => {
    videoStore.resetPagination();
    videoStore.loadVideos();

    // Subscribe to pagination changes
    const unsubscribe = videoPagination.subscribe(pagination => {
      hasMore = pagination.hasMore;
    });

    return unsubscribe;
  });

  function handleLoadMore() {
    if (hasMore && !$isLoading) {
      videoStore.loadMoreVideos();
    }
  }
</script>

<svelte:head>
  <title>Video Platform - Home</title>
</svelte:head>

<div class="home">
  <h1>Latest Videos</h1>

  {#if $videoList.length === 0 && !$isLoading}
    <p>No videos available yet. Be the first to upload!</p>
  {:else}
    <VideoGrid
      videoList={$videoList}
      {hasMore}
      isLoading={$isLoading}
      on:loadMore={handleLoadMore}
    />
  {/if}
</div>

<style>
  .home {
    max-width: 1200px;
    margin: 0 auto;
  }
</style>