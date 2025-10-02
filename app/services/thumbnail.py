import os
import uuid
import ffmpeg
from typing import List, Optional
from PIL import Image
from app.core.config import settings

try:
    import cv2
except ImportError:
    cv2 = None


class ThumbnailGenerator:
    def __init__(self):
        self.thumbnail_sizes = [
            (320, 180),   # Small
            (640, 360),   # Medium
            (1280, 720),  # Large
        ]

    def extract_video_info(self, video_path: str) -> dict:
        """Extract basic video information using ffmpeg"""
        try:
            probe = ffmpeg.probe(video_path)
            video_info = next(stream for stream in probe['streams'] if stream['codec_type'] == 'video')

            duration = float(video_info.get('duration', 0))
            width = int(video_info.get('width', 0))
            height = int(video_info.get('height', 0))
            fps = eval(video_info.get('r_frame_rate', '0/1'))

            return {
                'duration': duration,
                'width': width,
                'height': height,
                'fps': fps,
                'format': video_info.get('codec_name', 'unknown')
            }
        except Exception as e:
            print(f"Error extracting video info: {e}")
            return {}

    def generate_thumbnail_at_time(self, video_path: str, output_path: str, time_seconds: float = 1.0, size: tuple = (640, 360)) -> bool:
        """Generate a single thumbnail at specific time"""
        try:
            (
                ffmpeg
                .input(video_path, ss=time_seconds)
                .output(output_path, vframes=1, format='image2', vcodec='png')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )

            # Resize thumbnail
            self._resize_image(output_path, size)
            return True

        except ffmpeg.Error as e:
            print(f"FFmpeg error: {e.stderr.decode()}")
            return False
        except Exception as e:
            print(f"Error generating thumbnail: {e}")
            return False

    def generate_multiple_thumbnails(self, video_path: str, output_dir: str, video_id: int, count: int = 5) -> List[str]:
        """Generate multiple thumbnails at different time intervals"""
        video_info = self.extract_video_info(video_path)
        duration = video_info.get('duration', 10)

        thumbnails = []

        # Generate thumbnails at different intervals
        for i in range(count):
            time_offset = (duration / (count + 1)) * (i + 1)

            for size_name, size in zip(['small', 'medium', 'large'], self.thumbnail_sizes):
                thumbnail_filename = f"video_{video_id}_thumb_{i}_{size_name}.png"
                thumbnail_path = os.path.join(output_dir, thumbnail_filename)

                os.makedirs(output_dir, exist_ok=True)

                if self.generate_thumbnail_at_time(video_path, thumbnail_path, time_offset, size):
                    thumbnails.append({
                        'path': thumbnail_path,
                        'filename': thumbnail_filename,
                        'size': size_name,
                        'time_offset': time_offset,
                        'index': i
                    })

        return thumbnails

    def generate_main_thumbnail(self, video_path: str, output_dir: str, video_id: int) -> Optional[str]:
        """Generate main thumbnail for video card display"""
        video_info = self.extract_video_info(video_path)
        duration = video_info.get('duration', 10)

        # Use 10% into the video or 3 seconds, whichever is smaller
        time_offset = min(duration * 0.1, 3.0)

        thumbnail_filename = f"video_{video_id}_main.png"
        thumbnail_path = os.path.join(output_dir, thumbnail_filename)

        os.makedirs(output_dir, exist_ok=True)

        if self.generate_thumbnail_at_time(video_path, thumbnail_path, time_offset, (640, 360)):
            return thumbnail_filename

        return None

    def _resize_image(self, image_path: str, size: tuple):
        """Resize image maintaining aspect ratio"""
        try:
            with Image.open(image_path) as img:
                # Calculate aspect ratio
                original_width, original_height = img.size
                target_width, target_height = size

                # Calculate scaling factor
                width_ratio = target_width / original_width
                height_ratio = target_height / original_height
                scale_factor = min(width_ratio, height_ratio)

                # Calculate new dimensions
                new_width = int(original_width * scale_factor)
                new_height = int(original_height * scale_factor)

                # Resize and save
                resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

                # Create final image with target size and black background
                final_img = Image.new('RGB', size, (0, 0, 0))

                # Center the resized image
                x_offset = (target_width - new_width) // 2
                y_offset = (target_height - new_height) // 2
                final_img.paste(resized_img, (x_offset, y_offset))

                final_img.save(image_path, 'PNG', optimize=True)

        except Exception as e:
            print(f"Error resizing image: {e}")

    def generate_sprite_sheet(self, video_path: str, output_path: str, columns: int = 10, rows: int = 10) -> bool:
        """Generate sprite sheet for video scrubbing preview"""
        try:
            video_info = self.extract_video_info(video_path)
            duration = video_info.get('duration', 10)

            total_thumbs = columns * rows
            interval = duration / total_thumbs

            # Temporary directory for individual frames
            temp_dir = f"/tmp/sprite_frames_{uuid.uuid4().hex[:8]}"
            os.makedirs(temp_dir, exist_ok=True)

            # Generate individual frames
            frame_paths = []
            for i in range(total_thumbs):
                time_offset = interval * i
                frame_path = os.path.join(temp_dir, f"frame_{i:03d}.png")

                if self.generate_thumbnail_at_time(video_path, frame_path, time_offset, (160, 90)):
                    frame_paths.append(frame_path)

            # Create sprite sheet
            if frame_paths:
                self._create_sprite_sheet(frame_paths, output_path, columns, rows, (160, 90))

            # Cleanup temp files
            for frame_path in frame_paths:
                if os.path.exists(frame_path):
                    os.remove(frame_path)
            os.rmdir(temp_dir)

            return os.path.exists(output_path)

        except Exception as e:
            print(f"Error generating sprite sheet: {e}")
            return False

    def _create_sprite_sheet(self, frame_paths: List[str], output_path: str, columns: int, rows: int, frame_size: tuple):
        """Create sprite sheet from individual frames"""
        try:
            sprite_width = columns * frame_size[0]
            sprite_height = rows * frame_size[1]

            sprite_sheet = Image.new('RGB', (sprite_width, sprite_height), (0, 0, 0))

            for i, frame_path in enumerate(frame_paths[:columns * rows]):
                if os.path.exists(frame_path):
                    with Image.open(frame_path) as frame:
                        row = i // columns
                        col = i % columns
                        x = col * frame_size[0]
                        y = row * frame_size[1]

                        sprite_sheet.paste(frame, (x, y))

            sprite_sheet.save(output_path, 'PNG', optimize=True)

        except Exception as e:
            print(f"Error creating sprite sheet: {e}")


def get_thumbnail_path(video_id: int, filename: str) -> str:
    """Get full path for thumbnail file"""
    thumbnail_dir = os.path.join(settings.UPLOAD_PATH, 'thumbnails')
    return os.path.join(thumbnail_dir, filename)

def get_thumbnail_url(video_id: int, filename: str) -> str:
    """Get URL for thumbnail access"""
    return f"/api/thumbnails/{filename}"