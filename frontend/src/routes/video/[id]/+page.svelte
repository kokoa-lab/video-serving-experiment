<script>
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { videoStore, currentVideo } from '../../../stores/videos.js';
  import { videos } from '$lib/api.js';
  import CustomVideoPlayer from '../../../components/CustomVideoPlayer.svelte';

  let lastRecordedTime = 0;

  $: videoId = $page.params.id;

  // Sample subtitle data - in real app, this would come from API
  $: subtitles = $currentVideo ? [
    // Example subtitle tracks - you can add more languages
    // {
    //   src: '/api/subtitles/video_' + $currentVideo.id + '_en.vtt',
    //   lang: 'en',
    //   label: 'English'
    // },
    // {
    //   src: '/api/subtitles/video_' + $currentVideo.id + '_ko.vtt',
    //   lang: 'ko',
    //   label: '한국어'
    // }
  ] : [];

  onMount(async () => {
    if (videoId) {
      await videoStore.loadVideo(videoId);
    }
  });

  function handlePlay() {
    console.log('Video started playing');
  }

  function handlePause() {
    recordWatchTime();
  }

  function handleTimeUpdate(event) {
    const currentTime = event.detail.currentTime;

    // Record watch time every 10 seconds
    if (Math.floor(currentTime) % 10 === 0 && Math.floor(currentTime) !== lastRecordedTime) {
      lastRecordedTime = Math.floor(currentTime);
      recordWatchTime(currentTime);
    }
  }

  function handleEnded() {
    recordWatchTime();
  }

  function handleRateChange(event) {
    console.log('Playback rate changed to:', event.detail.playbackRate);
  }

  function handleError(event) {
    console.error('Video error:', event);
  }

  async function recordWatchTime(currentTime = 0) {
    if ($currentVideo && currentTime >= 0) {
      try {
        await videos.recordView($currentVideo.id, Math.floor(currentTime));
      } catch (error) {
        console.error('Failed to record view:', error);
      }
    }
  }

  function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString();
  }
</script>

<svelte:head>
  <title>{$currentVideo?.title || 'Video'} - Video Platform</title>
</svelte:head>

{#if $currentVideo}
  <div class="video-page">
    <div class="video-player-container">
      <CustomVideoPlayer
        src={videos.getStreamUrl($currentVideo.id)}
        poster={$currentVideo.thumbnail_path ? videos.getThumbnailUrl($currentVideo.thumbnail_path) : ''}
        videoId={$currentVideo.id}
        {subtitles}
        on:play={handlePlay}
        on:pause={handlePause}
        on:timeupdate={handleTimeUpdate}
        on:ended={handleEnded}
        on:ratechange={handleRateChange}
        on:error={handleError}
      />
    </div>

    <div class="video-details">
      <h1>{$currentVideo.title}</h1>

      <div class="video-stats">
        <span>{$currentVideo.views} views</span>
        <span>• Uploaded on {formatDate($currentVideo.created_at)}</span>
        {#if $currentVideo.duration}
          <span>• {Math.floor($currentVideo.duration / 60)}:{($currentVideo.duration % 60).toString().padStart(2, '0')}</span>
        {/if}
        {#if $currentVideo.width && $currentVideo.height}
          <span>• {$currentVideo.width}x{$currentVideo.height}</span>
        {/if}
      </div>

      {#if $currentVideo.description}
        <div class="video-description">
          <h3>Description</h3>
          <p>{$currentVideo.description}</p>
        </div>
      {/if}

      <!-- Video info section -->
      <div class="video-info-section">
        <h3>Video Information</h3>
        <div class="info-grid">
          {#if $currentVideo.format}
            <div class="info-item">
              <strong>Format:</strong> {$currentVideo.format.toUpperCase()}
            </div>
          {/if}
          {#if $currentVideo.fps}
            <div class="info-item">
              <strong>Frame Rate:</strong> {$currentVideo.fps} FPS
            </div>
          {/if}
          {#if $currentVideo.file_size}
            <div class="info-item">
              <strong>File Size:</strong> {(($currentVideo.file_size / 1024 / 1024)).toFixed(2)} MB
            </div>
          {/if}
        </div>
      </div>

      <!-- Keyboard shortcuts help -->
      <div class="keyboard-shortcuts">
        <h3>Keyboard Shortcuts</h3>
        <div class="shortcuts-grid">
          <div class="shortcut-item">
            <kbd>Space</kbd> or <kbd>K</kbd> - Play/Pause
          </div>
          <div class="shortcut-item">
            <kbd>←</kbd> / <kbd>→</kbd> - Seek 10s backward/forward
          </div>
          <div class="shortcut-item">
            <kbd>↑</kbd> / <kbd>↓</kbd> - Volume up/down
          </div>
          <div class="shortcut-item">
            <kbd>M</kbd> - Mute/Unmute
          </div>
          <div class="shortcut-item">
            <kbd>F</kbd> - Fullscreen
          </div>
          <div class="shortcut-item">
            <kbd>C</kbd> - Toggle subtitles
          </div>
        </div>
      </div>
    </div>
  </div>
{:else}
  <div class="loading">
    <div class="spinner"></div>
    <p>Loading video...</p>
  </div>
{/if}

<style>
  .video-page {
    max-width: 900px;
    margin: 0 auto;
  }

  .video-player-container {
    width: 100%;
    margin-bottom: 2rem;
  }

  .video-details {
    background: white;
    padding: 2rem;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  }

  .video-details h1 {
    margin: 0 0 1rem 0;
    color: #333;
    font-size: 1.8rem;
  }

  .video-stats {
    color: #666;
    margin-bottom: 1.5rem;
    font-size: 0.9rem;
  }

  .video-description {
    margin-top: 2rem;
    padding-top: 1.5rem;
    border-top: 1px solid #eee;
  }

  .video-description h3 {
    margin: 0 0 1rem 0;
    color: #333;
  }

  .video-description p {
    color: #666;
    line-height: 1.6;
    white-space: pre-wrap;
  }

  .video-info-section {
    margin-top: 2rem;
    padding-top: 1.5rem;
    border-top: 1px solid #eee;
  }

  .video-info-section h3 {
    margin: 0 0 1rem 0;
    color: #333;
  }

  .info-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
  }

  .info-item {
    color: #666;
    font-size: 0.9rem;
  }

  .info-item strong {
    color: #333;
  }

  .keyboard-shortcuts {
    margin-top: 2rem;
    padding-top: 1.5rem;
    border-top: 1px solid #eee;
  }

  .keyboard-shortcuts h3 {
    margin: 0 0 1rem 0;
    color: #333;
  }

  .shortcuts-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 0.5rem;
  }

  .shortcut-item {
    color: #666;
    font-size: 0.9rem;
    display: flex;
    align-items: center;
  }

  kbd {
    background: #f1f3f4;
    border: 1px solid #dadce0;
    border-radius: 3px;
    color: #3c4043;
    display: inline-block;
    font-family: monospace;
    font-size: 0.8rem;
    line-height: 1;
    padding: 2px 4px;
    margin-right: 4px;
  }

  @media (max-width: 768px) {
    .video-page {
      margin: 0;
    }

    .video-details {
      border-radius: 0;
      margin: 0;
      padding: 1.5rem;
    }

    .video-details h1 {
      font-size: 1.4rem;
    }

    .info-grid,
    .shortcuts-grid {
      grid-template-columns: 1fr;
    }
  }
</style>