import os
import mimetypes
from typing import Generator, Optional
from fastapi import Request, Response
from fastapi.responses import StreamingResponse


class VideoStreamer:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.file_size = os.path.getsize(file_path)
        self.chunk_size = 1024 * 1024  # 1MB chunks

    def get_content_type(self) -> str:
        content_type, _ = mimetypes.guess_type(self.file_path)
        return content_type or 'video/mp4'

    def _get_range_header(self, request: Request) -> tuple[int, int]:
        """Parse Range header and return start, end positions"""
        range_header = request.headers.get('range')
        if not range_header:
            return 0, self.file_size - 1

        try:
            range_value = range_header.replace('bytes=', '')
            if '-' not in range_value:
                return 0, self.file_size - 1

            start_str, end_str = range_value.split('-', 1)
            start = int(start_str) if start_str else 0
            end = int(end_str) if end_str else self.file_size - 1

            # Ensure valid range
            start = max(0, start)
            end = min(self.file_size - 1, end)

            return start, end
        except (ValueError, IndexError):
            return 0, self.file_size - 1

    def _generate_chunks(self, start: int, end: int) -> Generator[bytes, None, None]:
        """Generate file chunks efficiently"""
        current_pos = start
        remaining = end - start + 1

        with open(self.file_path, 'rb') as file:
            file.seek(start)

            while remaining > 0:
                chunk_size = min(self.chunk_size, remaining)
                chunk = file.read(chunk_size)

                if not chunk:
                    break

                remaining -= len(chunk)
                current_pos += len(chunk)
                yield chunk

    def stream_video(self, request: Request) -> StreamingResponse:
        """Stream video with proper Range request support"""
        start, end = self._get_range_header(request)
        content_length = end - start + 1

        headers = {
            'Accept-Ranges': 'bytes',
            'Content-Type': self.get_content_type(),
            'Content-Length': str(content_length),
            'Cache-Control': 'public, max-age=3600',
            'ETag': f'"{os.path.getmtime(self.file_path)}-{self.file_size}"'
        }

        # Handle range requests
        if request.headers.get('range'):
            headers['Content-Range'] = f'bytes {start}-{end}/{self.file_size}'
            status_code = 206  # Partial Content
        else:
            status_code = 200

        return StreamingResponse(
            self._generate_chunks(start, end),
            status_code=status_code,
            headers=headers
        )


class AdaptiveStreamer(VideoStreamer):
    """Enhanced streamer with adaptive bitrate capabilities"""

    def __init__(self, file_path: str):
        super().__init__(file_path)
        self.adaptive_chunk_size = self._calculate_adaptive_chunk_size()

    def _calculate_adaptive_chunk_size(self) -> int:
        """Calculate optimal chunk size based on file size"""
        if self.file_size < 10 * 1024 * 1024:  # < 10MB
            return 256 * 1024  # 256KB
        elif self.file_size < 100 * 1024 * 1024:  # < 100MB
            return 512 * 1024  # 512KB
        else:
            return 1024 * 1024  # 1MB

    def _generate_adaptive_chunks(self, start: int, end: int) -> Generator[bytes, None, None]:
        """Generate chunks with adaptive sizing"""
        current_pos = start
        remaining = end - start + 1

        with open(self.file_path, 'rb') as file:
            file.seek(start)

            while remaining > 0:
                # Adapt chunk size based on remaining data
                if remaining < self.adaptive_chunk_size:
                    chunk_size = remaining
                else:
                    chunk_size = self.adaptive_chunk_size

                chunk = file.read(chunk_size)
                if not chunk:
                    break

                remaining -= len(chunk)
                yield chunk

    def stream_video(self, request: Request) -> StreamingResponse:
        """Stream with adaptive chunking"""
        start, end = self._get_range_header(request)
        content_length = end - start + 1

        headers = {
            'Accept-Ranges': 'bytes',
            'Content-Type': self.get_content_type(),
            'Content-Length': str(content_length),
            'Cache-Control': 'public, max-age=3600',
            'ETag': f'"{os.path.getmtime(self.file_path)}-{self.file_size}"',
            'X-Content-Type-Options': 'nosniff'
        }

        if request.headers.get('range'):
            headers['Content-Range'] = f'bytes {start}-{end}/{self.file_size}'
            status_code = 206
        else:
            status_code = 200

        return StreamingResponse(
            self._generate_adaptive_chunks(start, end),
            status_code=status_code,
            headers=headers
        )


def create_streaming_response(file_path: str, request: Request, adaptive: bool = True) -> StreamingResponse:
    """Factory function to create appropriate streaming response"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Video file not found: {file_path}")

    streamer_class = AdaptiveStreamer if adaptive else VideoStreamer
    streamer = streamer_class(file_path)
    return streamer.stream_video(request)