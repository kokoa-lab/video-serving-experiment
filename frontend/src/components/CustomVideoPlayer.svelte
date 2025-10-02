<script>
  import { createEventDispatcher, onMount, onDestroy } from 'svelte';

  export let src = '';
  export let poster = '';
  export let autoplay = false;
  export let muted = false;
  export let subtitles = []; // Array of subtitle tracks
  export let videoId = null; // Video ID for thumbnail preview

  const dispatch = createEventDispatcher();

  let videoElement;
  let playerContainer;
  let controlsContainer;
  let progressContainer;
  let volumeContainer;
  let speedContainer;
  let subtitleContainer;

  // Player state
  let isPlaying = false;
  let currentTime = 0;
  let duration = 0;
  let buffered = 0;
  let volume = 1;
  let isMuted = false;
  let isFullscreen = false;
  let showControls = true;
  let playbackRate = 1;
  let currentSubtitle = null;
  let showSubtitles = false;
  let subtitleText = '';

  // UI state
  let showSpeedMenu = false;
  let showSubtitleMenu = false;
  let showVolumeSlider = false;
  let showThumbnailPreview = false;
  let thumbnailPreviewSrc = '';
  let thumbnailPreviewTime = 0;
  let thumbnailPreviewPosition = { x: 0, y: 0 };
  let controlsTimeout;
  let isPictureInPicture = false;
  let timelineThumbnails = null;

  // Available playback speeds
  const playbackSpeeds = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2];

  // Timeline thumbnail functions
  async function loadTimelineThumbnails() {
    try {
      const response = await fetch(`/api/timeline-thumbnails/video/${videoId}`);
      if (response.ok) {
        const data = await response.json();
        timelineThumbnails = data;
      }
    } catch (error) {
      console.error('Failed to load timeline thumbnails:', error);
    }
  }

  async function handleProgressHover(event) {
    if (!timelineThumbnails || !duration) return;

    const rect = progressContainer.getBoundingClientRect();
    const hoverX = event.clientX - rect.left;
    const hoverTime = (hoverX / rect.width) * duration;

    try {
      const response = await fetch(
        `/api/timeline-thumbnails/video/${videoId}/at-time?time=${hoverTime}&count=${timelineThumbnails.thumbnail_count || 100}`
      );

      if (response.ok) {
        const data = await response.json();
        if (data.thumbnail) {
          thumbnailPreviewSrc = data.thumbnail.url;
          thumbnailPreviewTime = data.thumbnail.time_seconds;
          thumbnailPreviewPosition = {
            x: Math.max(80, Math.min(rect.width - 80, hoverX)),
            y: rect.top - 120
          };
          showThumbnailPreview = true;
        }
      }
    } catch (error) {
      console.error('Failed to get thumbnail at time:', error);
    }
  }

  function handleProgressLeave() {
    showThumbnailPreview = false;
  }

  // Picture-in-Picture functions
  async function togglePictureInPicture() {
    if (!videoElement) return;

    try {
      if (isPictureInPicture) {
        await document.exitPictureInPicture();
      } else {
        await videoElement.requestPictureInPicture();
      }
    } catch (error) {
      console.error('Picture-in-Picture error:', error);
    }
  }

  function handleEnterPiP() {
    isPictureInPicture = true;
    dispatch('enterpictureinpicture');
  }

  function handleLeavePiP() {
    isPictureInPicture = false;
    dispatch('leavepictureinpicture');
  }

  onMount(() => {
    if (videoElement) {
      // Set initial volume
      videoElement.volume = volume;
      videoElement.muted = muted;

      // Load subtitles
      loadSubtitles();

      // Listen for Picture-in-Picture events
      videoElement.addEventListener('enterpictureinpicture', handleEnterPiP);
      videoElement.addEventListener('leavepictureinpicture', handleLeavePiP);
    }

    // Hide controls after inactivity
    resetControlsTimeout();

    // Load timeline thumbnails if videoId is provided
    if (videoId) {
      loadTimelineThumbnails();
    }
  });

  onDestroy(() => {
    if (controlsTimeout) {
      clearTimeout(controlsTimeout);
    }
  });

  function loadSubtitles() {
    if (subtitles && subtitles.length > 0) {
      subtitles.forEach((subtitle, index) => {
        const track = document.createElement('track');
        track.kind = 'subtitles';
        track.src = subtitle.src;
        track.srclang = subtitle.lang;
        track.label = subtitle.label;
        track.default = index === 0;

        videoElement.appendChild(track);
      });
    }
  }

  function togglePlay() {
    if (isPlaying) {
      videoElement.pause();
    } else {
      videoElement.play();
    }
  }

  function handlePlay() {
    isPlaying = true;
    dispatch('play');
  }

  function handlePause() {
    isPlaying = false;
    dispatch('pause');
  }

  function handleTimeUpdate() {
    currentTime = videoElement.currentTime;
    dispatch('timeupdate', { currentTime, duration });

    // Update subtitle display
    updateSubtitleDisplay();
  }

  function handleLoadedMetadata() {
    duration = videoElement.duration;
    dispatch('loadedmetadata', { duration });
  }

  function handleProgress() {
    if (videoElement.buffered.length > 0) {
      buffered = videoElement.buffered.end(videoElement.buffered.length - 1);
    }
  }

  function handleVolumeChange() {
    volume = videoElement.volume;
    isMuted = videoElement.muted;
  }

  function handleEnded() {
    isPlaying = false;
    dispatch('ended');
  }

  function handleError(event) {
    dispatch('error', event);
  }

  function seekTo(time) {
    videoElement.currentTime = time;
  }

  function handleProgressClick(event) {
    const rect = progressContainer.getBoundingClientRect();
    const clickX = event.clientX - rect.left;
    const newTime = (clickX / rect.width) * duration;
    seekTo(newTime);
  }

  function setVolume(newVolume) {
    volume = Math.max(0, Math.min(1, newVolume));
    videoElement.volume = volume;
    isMuted = volume === 0;
    videoElement.muted = isMuted;
  }

  function toggleMute() {
    isMuted = !isMuted;
    videoElement.muted = isMuted;
  }

  function handleVolumeSliderChange(event) {
    setVolume(parseFloat(event.target.value));
  }

  function setPlaybackSpeed(speed) {
    playbackRate = speed;
    videoElement.playbackRate = speed;
    showSpeedMenu = false;
    dispatch('ratechange', { playbackRate: speed });
  }

  function toggleFullscreen() {
    if (!isFullscreen) {
      if (playerContainer.requestFullscreen) {
        playerContainer.requestFullscreen();
      } else if (playerContainer.mozRequestFullScreen) {
        playerContainer.mozRequestFullScreen();
      } else if (playerContainer.webkitRequestFullscreen) {
        playerContainer.webkitRequestFullscreen();
      }
    } else {
      if (document.exitFullscreen) {
        document.exitFullscreen();
      } else if (document.mozCancelFullScreen) {
        document.mozCancelFullScreen();
      } else if (document.webkitExitFullscreen) {
        document.webkitExitFullscreen();
      }
    }
  }

  function handleFullscreenChange() {
    isFullscreen = !!(document.fullscreenElement || document.mozFullScreenElement || document.webkitFullscreenElement);
  }

  function toggleSubtitles() {
    showSubtitles = !showSubtitles;

    if (videoElement.textTracks.length > 0) {
      Array.from(videoElement.textTracks).forEach(track => {
        track.mode = showSubtitles ? 'showing' : 'hidden';
      });
    }
  }

  function selectSubtitle(subtitleIndex) {
    if (videoElement.textTracks.length > 0) {
      Array.from(videoElement.textTracks).forEach((track, index) => {
        track.mode = index === subtitleIndex ? 'showing' : 'hidden';
      });

      currentSubtitle = subtitleIndex;
      showSubtitles = subtitleIndex >= 0;
      showSubtitleMenu = false;
    }
  }

  function updateSubtitleDisplay() {
    if (showSubtitles && currentSubtitle !== null && videoElement.textTracks[currentSubtitle]) {
      const track = videoElement.textTracks[currentSubtitle];
      const activeCue = Array.from(track.activeCues || []).find(cue =>
        currentTime >= cue.startTime && currentTime <= cue.endTime
      );

      subtitleText = activeCue ? activeCue.text : '';
    } else {
      subtitleText = '';
    }
  }

  function resetControlsTimeout() {
    if (controlsTimeout) {
      clearTimeout(controlsTimeout);
    }

    showControls = true;
    controlsTimeout = setTimeout(() => {
      if (isPlaying) {
        showControls = false;
      }
    }, 3000);
  }

  function handleMouseMove() {
    resetControlsTimeout();
  }

  function handleKeydown(event) {
    switch (event.key) {
      case ' ':
      case 'k':
        event.preventDefault();
        togglePlay();
        break;
      case 'ArrowLeft':
        event.preventDefault();
        seekTo(currentTime - 10);
        break;
      case 'ArrowRight':
        event.preventDefault();
        seekTo(currentTime + 10);
        break;
      case 'ArrowUp':
        event.preventDefault();
        setVolume(volume + 0.1);
        break;
      case 'ArrowDown':
        event.preventDefault();
        setVolume(volume - 0.1);
        break;
      case 'm':
        event.preventDefault();
        toggleMute();
        break;
      case 'f':
        event.preventDefault();
        toggleFullscreen();
        break;
      case 'c':
        event.preventDefault();
        toggleSubtitles();
        break;
    }
  }

  function formatTime(seconds) {
    if (isNaN(seconds)) return '0:00';
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  }

  // Close menus when clicking outside
  function handleContainerClick(event) {
    if (!event.target.closest('.speed-menu') && !event.target.closest('.speed-button')) {
      showSpeedMenu = false;
    }
    if (!event.target.closest('.subtitle-menu') && !event.target.closest('.subtitle-button')) {
      showSubtitleMenu = false;
    }
    if (!event.target.closest('.volume-container')) {
      showVolumeSlider = false;
    }
  }

  $: progressPercentage = duration ? (currentTime / duration) * 100 : 0;
  $: bufferedPercentage = duration ? (buffered / duration) * 100 : 0;
</script>

<svelte:document on:fullscreenchange={handleFullscreenChange} />

<div
  class="video-player"
  class:fullscreen={isFullscreen}
  bind:this={playerContainer}
  on:mousemove={handleMouseMove}
  on:click={handleContainerClick}
  tabindex="0"
  on:keydown={handleKeydown}
>
  <video
    bind:this={videoElement}
    {src}
    {poster}
    {autoplay}
    {muted}
    preload="metadata"
    on:play={handlePlay}
    on:pause={handlePause}
    on:timeupdate={handleTimeUpdate}
    on:loadedmetadata={handleLoadedMetadata}
    on:progress={handleProgress}
    on:volumechange={handleVolumeChange}
    on:ended={handleEnded}
    on:error={handleError}
    on:click={togglePlay}
  >
    Your browser does not support the video tag.
  </video>

  <!-- Subtitle overlay -->
  {#if subtitleText}
    <div class="subtitle-overlay">
      <div class="subtitle-text">{@html subtitleText}</div>
    </div>
  {/if}

  <!-- Custom controls -->
  <div
    class="controls"
    class:hidden={!showControls}
    bind:this={controlsContainer}
  >
    <!-- Progress bar -->
    <div
      class="progress-container"
      bind:this={progressContainer}
      on:click={handleProgressClick}
      on:mousemove={handleProgressHover}
      on:mouseleave={handleProgressLeave}
    >
      <div class="progress-bar">
        <div class="progress-buffered" style="width: {bufferedPercentage}%"></div>
        <div class="progress-played" style="width: {progressPercentage}%"></div>
        <div class="progress-thumb" style="left: {progressPercentage}%"></div>
      </div>

      <!-- Thumbnail preview -->
      {#if showThumbnailPreview && thumbnailPreviewSrc}
        <div
          class="thumbnail-preview"
          style="left: {thumbnailPreviewPosition.x}px; bottom: 25px;"
        >
          <img src={thumbnailPreviewSrc} alt="Preview" />
          <div class="thumbnail-time">{formatTime(thumbnailPreviewTime)}</div>
        </div>
      {/if}
    </div>

    <!-- Control buttons -->
    <div class="control-bar">
      <div class="control-group left">
        <!-- Play/Pause button -->
        <button class="control-button play-pause" on:click={togglePlay}>
          {#if isPlaying}
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path d="M6 4h4v16H6V4zm8 0h4v16h-4V4z"/>
            </svg>
          {:else}
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path d="M8 5v14l11-7z"/>
            </svg>
          {/if}
        </button>

        <!-- Volume controls -->
        <div class="volume-container" bind:this={volumeContainer}>
          <button
            class="control-button volume-button"
            on:click={toggleMute}
          >
            {#if isMuted || volume === 0}
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M16.5 12c0-1.77-1.02-3.29-2.5-4.03v2.21l2.45 2.45c.03-.2.05-.41.05-.63zm2.5 0c0 .94-.2 1.82-.54 2.64l1.51 1.51C20.63 14.91 21 13.5 21 12c0-4.28-2.99-7.86-7-8.77v2.06c2.89.86 5 3.54 5 6.71zM4.27 3L3 4.27 7.73 9H3v6h4l5 5v-6.73l4.25 4.25c-.67.52-1.42.93-2.25 1.18v2.06c1.38-.31 2.63-.95 3.69-1.81L19.73 21 21 19.73l-9-9L4.27 3zM12 4L9.91 6.09 12 8.18V4z"/>
              </svg>
            {:else if volume < 0.5}
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M7 9v6h4l5 5V4l-5 5H7z"/>
              </svg>
            {:else}
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/>
              </svg>
            {/if}
          </button>

          <div class="volume-slider">
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={volume}
              on:input={handleVolumeSliderChange}
              class="volume-range"
            />
            <div class="volume-percentage">{Math.round(volume * 100)}%</div>
          </div>
        </div>

        <!-- Time display -->
        <div class="time-display">
          <span>{formatTime(currentTime)}</span>
          <span class="separator">/</span>
          <span>{formatTime(duration)}</span>
        </div>
      </div>

      <div class="control-group right">
        <!-- Subtitle button -->
        {#if subtitles.length > 0}
          <div class="subtitle-container">
            <button class="control-button subtitle-button" on:click={() => showSubtitleMenu = !showSubtitleMenu}>
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zM4 12h4v2H4v-2zm10 6H4v-2h10v2zm6 0h-4v-2h4v2zm0-4H10v-2h10v2z"/>
              </svg>
            </button>

            {#if showSubtitleMenu}
              <div class="subtitle-menu">
                <button on:click={() => selectSubtitle(-1)} class:active={!showSubtitles}>
                  Off
                </button>
                {#each subtitles as subtitle, index}
                  <button on:click={() => selectSubtitle(index)} class:active={currentSubtitle === index}>
                    {subtitle.label}
                  </button>
                {/each}
              </div>
            {/if}
          </div>
        {/if}

        <!-- Speed control -->
        <div class="speed-container">
          <button class="control-button speed-button" on:click={() => showSpeedMenu = !showSpeedMenu}>
            <span class="speed-text">{playbackRate}x</span>
          </button>

          {#if showSpeedMenu}
            <div class="speed-menu">
              {#each playbackSpeeds as speed}
                <button on:click={() => setPlaybackSpeed(speed)} class:active={playbackRate === speed}>
                  {speed}x
                </button>
              {/each}
            </div>
          {/if}
        </div>

        <!-- Picture-in-Picture button -->
        {#if 'pictureInPictureEnabled' in document}
          <button class="control-button pip-button" on:click={togglePictureInPicture} title="Picture-in-Picture">
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path d="M19 7h-8v6h8V7zm2-4H3c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h18c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 16H3V5h18v14z"/>
            </svg>
          </button>
        {/if}

        <!-- Fullscreen button -->
        <button class="control-button fullscreen-button" on:click={toggleFullscreen}>
          {#if isFullscreen}
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path d="M5 16h3v3h2v-5H5v2zm3-8H5v2h5V5H8v3zm6 11h2v-3h3v-2h-5v5zm2-11V5h-2v5h5V8h-3z"/>
            </svg>
          {:else}
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path d="M7 14H5v5h5v-2H7v-3zm-2-4h2V7h3V5H5v5zm12 7h-3v2h5v-5h-2v3zM14 5v2h3v3h2V5h-5z"/>
            </svg>
          {/if}
        </button>
      </div>
    </div>
  </div>

  <!-- Loading indicator -->
  {#if !duration}
    <div class="loading-indicator">
      <div class="spinner"></div>
    </div>
  {/if}
</div>

<style>
  .video-player {
    position: relative;
    width: 100%;
    background: #000;
    border-radius: 8px;
    overflow: hidden;
    outline: none;
  }

  .video-player.fullscreen {
    border-radius: 0;
  }

  video {
    width: 100%;
    height: auto;
    display: block;
  }

  .subtitle-overlay {
    position: absolute;
    bottom: 80px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 3;
  }

  .subtitle-text {
    background: rgba(0, 0, 0, 0.8);
    color: white;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 1.1rem;
    text-align: center;
    max-width: 80vw;
    word-wrap: break-word;
  }

  .controls {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    background: linear-gradient(transparent, rgba(0, 0, 0, 0.7));
    padding: 20px 16px 16px;
    transition: opacity 0.3s ease;
    z-index: 2;
  }

  .controls.hidden {
    opacity: 0;
    pointer-events: none;
  }

  .progress-container {
    margin-bottom: 12px;
    cursor: pointer;
  }

  .progress-bar {
    position: relative;
    height: 4px;
    background: rgba(255, 255, 255, 0.3);
    border-radius: 2px;
    overflow: hidden;
  }

  .progress-buffered {
    position: absolute;
    height: 100%;
    background: rgba(255, 255, 255, 0.5);
    border-radius: 2px;
  }

  .progress-played {
    position: absolute;
    height: 100%;
    background: #ff0000;
    border-radius: 2px;
  }

  .progress-thumb {
    position: absolute;
    top: 50%;
    width: 12px;
    height: 12px;
    background: #ff0000;
    border-radius: 50%;
    transform: translate(-50%, -50%);
    opacity: 0;
    transition: opacity 0.2s ease;
  }

  .progress-container:hover .progress-thumb {
    opacity: 1;
  }

  .control-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .control-group {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .control-button {
    background: none;
    border: none;
    color: white;
    cursor: pointer;
    padding: 8px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: background-color 0.2s ease;
  }

  .control-button:hover {
    background: rgba(255, 255, 255, 0.1);
  }

  .control-button svg {
    width: 24px;
    height: 24px;
  }

  .speed-text {
    font-size: 14px;
    font-weight: 500;
    min-width: 32px;
  }

  .volume-container {
    position: relative;
    display: flex;
    align-items: center;
    transition: all 0.3s ease;
  }

  .volume-container:hover {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 20px;
    padding: 0 8px;
  }

  .volume-slider {
    background: rgba(0, 0, 0, 0.9);
    padding: 8px 12px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    margin-left: 8px;
    opacity: 0;
    transform: translateX(-10px);
    transition: all 0.2s ease;
    pointer-events: none;
  }

  .volume-container:hover .volume-slider {
    opacity: 1;
    transform: translateX(0);
    pointer-events: auto;
  }

  .volume-range {
    width: 80px;
    height: 4px;
    background: rgba(255, 255, 255, 0.3);
    outline: none;
    border-radius: 2px;
    appearance: none;
  }

  .volume-range::-webkit-slider-thumb {
    appearance: none;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #ff0000;
    cursor: pointer;
  }

  .volume-range::-moz-range-thumb {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #ff0000;
    cursor: pointer;
    border: none;
  }

  .volume-percentage {
    color: white;
    font-size: 12px;
    font-weight: 500;
  }

  .time-display {
    color: white;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .separator {
    opacity: 0.7;
  }

  .speed-container,
  .subtitle-container {
    position: relative;
  }

  .speed-menu,
  .subtitle-menu {
    position: absolute;
    bottom: 100%;
    right: 0;
    background: rgba(0, 0, 0, 0.9);
    border-radius: 4px;
    padding: 4px;
    margin-bottom: 8px;
    min-width: 80px;
  }

  .speed-menu button,
  .subtitle-menu button {
    display: block;
    width: 100%;
    padding: 8px 12px;
    background: none;
    border: none;
    color: white;
    cursor: pointer;
    border-radius: 2px;
    font-size: 14px;
  }

  .speed-menu button:hover,
  .subtitle-menu button:hover {
    background: rgba(255, 255, 255, 0.1);
  }

  .speed-menu button.active,
  .subtitle-menu button.active {
    background: #ff0000;
  }

  .loading-indicator {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    z-index: 1;
  }

  .spinner {
    border: 3px solid rgba(255, 255, 255, 0.3);
    border-top: 3px solid white;
    border-radius: 50%;
    width: 40px;
    height: 40px;
    animation: spin 1s linear infinite;
  }

  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }

  /* Mobile responsive */
  @media (max-width: 768px) {
    .controls {
      padding: 16px 12px 12px;
    }

    .control-button svg {
      width: 20px;
      height: 20px;
    }

    .control-group {
      gap: 4px;
    }

    .time-display {
      font-size: 12px;
    }

    .speed-text {
      font-size: 12px;
      min-width: 28px;
    }

    .subtitle-text {
      font-size: 1rem;
      padding: 6px 12px;
    }
  }

  /* Thumbnail preview styles */
  .thumbnail-preview {
    position: absolute;
    z-index: 10;
    background: rgba(0, 0, 0, 0.9);
    border-radius: 6px;
    padding: 8px;
    transform: translateX(-50%);
    pointer-events: none;
  }

  .thumbnail-preview img {
    width: 160px;
    height: 90px;
    border-radius: 4px;
    display: block;
  }

  .thumbnail-time {
    color: white;
    font-size: 12px;
    text-align: center;
    margin-top: 4px;
    font-weight: 500;
  }

  /* Progress bar hover enhancements */
  .progress-container:hover .progress-bar {
    height: 6px;
  }

  .progress-container:hover .progress-thumb {
    opacity: 1;
    width: 14px;
    height: 14px;
  }

  /* Fullscreen styles */
  .video-player.fullscreen {
    width: 100vw !important;
    height: 100vh !important;
  }

  .video-player.fullscreen video {
    height: 100vh;
    object-fit: contain;
  }

  /* Picture-in-Picture indicator */
  .pip-button {
    opacity: 0.8;
  }

  .pip-button:hover {
    opacity: 1;
  }
</style>