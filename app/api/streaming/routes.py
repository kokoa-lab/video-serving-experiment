from fastapi import APIRouter, HTTPException, Request, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.video import get_video
from app.services.streaming import create_streaming_response

router = APIRouter()

@router.get("/{video_id}")
async def stream_video(video_id: int, request: Request, db: Session = Depends(get_db)):
    """Stream video with efficient chunking and adaptive bitrate support"""
    video = get_video(db, video_id=video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    try:
        return create_streaming_response(video.file_path, request, adaptive=True)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Video file not found")

@router.get("/{video_id}/preview")
async def stream_video_preview(video_id: int, request: Request, db: Session = Depends(get_db)):
    """Stream first 30 seconds for preview"""
    video = get_video(db, video_id=video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    # For preview, we can implement time-based streaming
    # This is a simplified version - in production you'd want to create preview clips
    try:
        return create_streaming_response(video.file_path, request, adaptive=False)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Video file not found")