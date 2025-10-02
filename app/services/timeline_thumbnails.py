import os
import json
import hashlib
import ffmpeg
from typing import List, Dict, Optional
from PIL import Image
from app.core.config import settings


class TimelineThumbnailGenerator:
    def __init__(self):
        self.thumbnail_size = (160, 90)  # Standard YouTube-like size
        self.default_count = 100  # Generate 100 thumbnails for timeline scrubbing
        self.cache_dir = os.path.join(settings.UPLOAD_PATH, 'timeline_cache')
        self.thumbnails_dir = os.path.join(settings.UPLOAD_PATH, 'timeline_thumbnails')

        # Ensure directories exist
        os.makedirs(self.cache_dir, exist_ok=True)
        os.makedirs(self.thumbnails_dir, exist_ok=True)

    def _get_cache_key(self, video_path: str, count: int) -> str:
        """Generate cache key based on video file and parameters"""
        # Use file path, modification time, and count for cache key
        file_stat = os.stat(video_path)
        cache_data = f"{video_path}:{file_stat.st_mtime}:{file_stat.st_size}:{count}"
        return hashlib.md5(cache_data.encode()).hexdigest()

    def _get_cache_file_path(self, cache_key: str) -> str:
        """Get cache file path for metadata"""
        return os.path.join(self.cache_dir, f"{cache_key}.json")

    def _get_video_info(self, video_path: str) -> dict:
        """Extract video information using ffmpeg"""
        try:
            probe = ffmpeg.probe(video_path)
            video_info = next(stream for stream in probe['streams'] if stream['codec_type'] == 'video')

            duration = float(video_info.get('duration', 0))
            width = int(video_info.get('width', 0))
            height = int(video_info.get('height', 0))

            return {
                'duration': duration,
                'width': width,
                'height': height
            }
        except Exception as e:
            print(f"Error getting video info: {e}")
            return {'duration': 0, 'width': 0, 'height': 0}

    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cache is valid and exists"""
        cache_file = self._get_cache_file_path(cache_key)
        if not os.path.exists(cache_file):
            return False

        try:
            with open(cache_file, 'r') as f:
                cache_data = json.load(f)

            # Check if all thumbnail files exist
            for thumbnail_info in cache_data.get('thumbnails', []):
                if not os.path.exists(thumbnail_info['path']):
                    return False

            return True
        except Exception:
            return False

    def _generate_single_thumbnail(self, video_path: str, time_seconds: float, output_path: str) -> bool:
        """Generate a single thumbnail at specific time"""
        try:
            # Generate thumbnail using ffmpeg
            (
                ffmpeg
                .input(video_path, ss=time_seconds)
                .output(output_path, vframes=1, format='image2', vcodec='png')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True, quiet=True)
            )

            # Resize to standard size
            self._resize_thumbnail(output_path, self.thumbnail_size)
            return True

        except ffmpeg.Error as e:
            print(f"FFmpeg error generating thumbnail: {e.stderr.decode() if e.stderr else str(e)}")
            return False
        except Exception as e:
            print(f"Error generating thumbnail: {e}")
            return False

    def _resize_thumbnail(self, image_path: str, size: tuple):
        """Resize thumbnail maintaining aspect ratio with letterboxing"""
        try:
            with Image.open(image_path) as img:
                # Calculate aspect ratio
                original_width, original_height = img.size
                target_width, target_height = size

                # Calculate scaling factor to fit within target size
                width_ratio = target_width / original_width
                height_ratio = target_height / original_height
                scale_factor = min(width_ratio, height_ratio)

                # Calculate new dimensions
                new_width = int(original_width * scale_factor)
                new_height = int(original_height * scale_factor)

                # Resize image
                resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

                # Create final image with letterboxing
                final_img = Image.new('RGB', size, (0, 0, 0))

                # Center the resized image
                x_offset = (target_width - new_width) // 2
                y_offset = (target_height - new_height) // 2
                final_img.paste(resized_img, (x_offset, y_offset))

                # Save optimized
                final_img.save(image_path, 'PNG', optimize=True)

        except Exception as e:
            print(f"Error resizing thumbnail: {e}")

    def generate_timeline_thumbnails(self, video_id: int, video_path: str, count: Optional[int] = None) -> Optional[Dict]:
        """Generate timeline thumbnails with smart caching"""
        if count is None:
            count = self.default_count

        # Generate cache key
        cache_key = self._get_cache_key(video_path, count)

        # Check if cache is valid
        if self._is_cache_valid(cache_key):
            print(f"Using cached thumbnails for video {video_id}")
            cache_file = self._get_cache_file_path(cache_key)
            with open(cache_file, 'r') as f:
                return json.load(f)

        print(f"Generating new timeline thumbnails for video {video_id}")

        # Get video information
        video_info = self._get_video_info(video_path)
        duration = video_info['duration']

        if duration <= 0:
            print(f"Invalid video duration: {duration}")
            return None

        # Calculate time intervals
        time_interval = duration / count
        thumbnails = []

        # Generate thumbnails
        for i in range(count):
            time_seconds = i * time_interval
            # Avoid the very end to prevent black frames
            if time_seconds >= duration - 0.5:
                time_seconds = duration - 0.5

            thumbnail_filename = f"timeline_{video_id}_{i:03d}.png"
            thumbnail_path = os.path.join(self.thumbnails_dir, thumbnail_filename)

            if self._generate_single_thumbnail(video_path, time_seconds, thumbnail_path):
                thumbnails.append({
                    'index': i,
                    'time_seconds': time_seconds,
                    'filename': thumbnail_filename,
                    'path': thumbnail_path,
                    'url': f"/api/timeline-thumbnails/{thumbnail_filename}"
                })

        # Create cache metadata
        cache_data = {
            'video_id': video_id,
            'cache_key': cache_key,
            'duration': duration,
            'count': len(thumbnails),
            'video_info': video_info,
            'thumbnails': thumbnails,
            'generated_at': __import__('time').time()
        }

        # Save cache metadata
        cache_file = self._get_cache_file_path(cache_key)
        try:
            with open(cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
        except Exception as e:
            print(f"Error saving cache metadata: {e}")

        return cache_data

    def get_timeline_thumbnails(self, video_id: int, video_path: str, count: Optional[int] = None) -> Optional[Dict]:
        """Get timeline thumbnails (from cache if available, generate if not)"""
        return self.generate_timeline_thumbnails(video_id, video_path, count)

    def get_thumbnail_at_time(self, timeline_data: Dict, time_seconds: float) -> Optional[Dict]:
        """Get the closest thumbnail for a specific time"""
        if not timeline_data or 'thumbnails' not in timeline_data:
            return None

        thumbnails = timeline_data['thumbnails']
        if not thumbnails:
            return None

        # Find closest thumbnail
        closest_thumbnail = min(
            thumbnails,
            key=lambda t: abs(t['time_seconds'] - time_seconds)
        )

        return closest_thumbnail

    def cleanup_old_cache(self, max_age_days: int = 7) -> int:
        """Clean up old cache files"""
        import time

        current_time = time.time()
        max_age_seconds = max_age_days * 24 * 60 * 60
        cleaned_count = 0

        try:
            # Clean cache metadata files
            for filename in os.listdir(self.cache_dir):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.cache_dir, filename)
                    file_age = current_time - os.path.getmtime(file_path)

                    if file_age > max_age_seconds:
                        try:
                            # Load cache data to clean associated thumbnails
                            with open(file_path, 'r') as f:
                                cache_data = json.load(f)

                            # Remove associated thumbnail files
                            for thumbnail_info in cache_data.get('thumbnails', []):
                                thumb_path = thumbnail_info.get('path')
                                if thumb_path and os.path.exists(thumb_path):
                                    os.remove(thumb_path)

                            # Remove cache metadata
                            os.remove(file_path)
                            cleaned_count += 1

                        except Exception as e:
                            print(f"Error cleaning cache file {file_path}: {e}")

            # Clean orphaned thumbnail files
            for filename in os.listdir(self.thumbnails_dir):
                if filename.startswith('timeline_'):
                    file_path = os.path.join(self.thumbnails_dir, filename)
                    file_age = current_time - os.path.getmtime(file_path)

                    if file_age > max_age_seconds:
                        try:
                            os.remove(file_path)
                        except Exception as e:
                            print(f"Error removing orphaned thumbnail {file_path}: {e}")

        except Exception as e:
            print(f"Error during cache cleanup: {e}")

        return cleaned_count

    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        try:
            cache_files = [f for f in os.listdir(self.cache_dir) if f.endswith('.json')]
            thumbnail_files = [f for f in os.listdir(self.thumbnails_dir) if f.startswith('timeline_')]

            total_cache_size = 0
            for filename in thumbnail_files:
                file_path = os.path.join(self.thumbnails_dir, filename)
                try:
                    total_cache_size += os.path.getsize(file_path)
                except OSError:
                    pass

            return {
                'cache_entries': len(cache_files),
                'thumbnail_files': len(thumbnail_files),
                'total_cache_size_mb': round(total_cache_size / (1024 * 1024), 2)
            }
        except Exception as e:
            print(f"Error getting cache stats: {e}")
            return {
                'cache_entries': 0,
                'thumbnail_files': 0,
                'total_cache_size_mb': 0
            }