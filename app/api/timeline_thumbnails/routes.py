import os
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session
from fastapi import Depends

from app.core.database import get_db
from app.core.config import settings
from app.services.video import get_video
from app.services.timeline_thumbnails import TimelineThumbnailGenerator

router = APIRouter()

@router.get("/{filename}")
async def serve_timeline_thumbnail(filename: str):
    """Serve timeline thumbnail images"""
    thumbnail_path = os.path.join(settings.UPLOAD_PATH, 'timeline_thumbnails', filename)

    if not os.path.exists(thumbnail_path):
        raise HTTPException(status_code=404, detail="Thumbnail not found")

    return FileResponse(
        thumbnail_path,
        media_type="image/png",
        headers={
            "Cache-Control": "public, max-age=86400",  # 24 hours
            "ETag": f'"{os.path.getmtime(thumbnail_path)}"'
        }
    )

@router.get("/video/{video_id}/generate")
async def generate_timeline_thumbnails(
    video_id: int,
    count: int = Query(default=100, ge=10, le=200),
    db: Session = Depends(get_db)
):
    """Generate timeline thumbnails for a video"""
    video = get_video(db, video_id=video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if not os.path.exists(video.file_path):
        raise HTTPException(status_code=404, detail="Video file not found")

    generator = TimelineThumbnailGenerator()

    try:
        result = generator.generate_timeline_thumbnails(
            video_id=video.id,
            video_path=video.file_path,
            count=count
        )

        if result is None:
            raise HTTPException(status_code=500, detail="Failed to generate thumbnails")

        return JSONResponse({
            "video_id": video.id,
            "duration": result['duration'],
            "thumbnail_count": result['count'],
            "thumbnails": result['thumbnails']
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating thumbnails: {str(e)}")

@router.get("/video/{video_id}")
async def get_timeline_thumbnails(
    video_id: int,
    count: int = Query(default=100, ge=10, le=200),
    db: Session = Depends(get_db)
):
    """Get timeline thumbnails for a video (cached if available)"""
    video = get_video(db, video_id=video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if not os.path.exists(video.file_path):
        raise HTTPException(status_code=404, detail="Video file not found")

    generator = TimelineThumbnailGenerator()

    try:
        result = generator.get_timeline_thumbnails(
            video_id=video.id,
            video_path=video.file_path,
            count=count
        )

        if result is None:
            raise HTTPException(status_code=500, detail="Failed to get thumbnails")

        return JSONResponse({
            "video_id": video.id,
            "duration": result['duration'],
            "thumbnail_count": result['count'],
            "thumbnails": result['thumbnails']
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting thumbnails: {str(e)}")

@router.get("/video/{video_id}/at-time")
async def get_thumbnail_at_time(
    video_id: int,
    time: float = Query(..., ge=0),
    count: int = Query(default=100, ge=10, le=200),
    db: Session = Depends(get_db)
):
    """Get the closest thumbnail for a specific time"""
    video = get_video(db, video_id=video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    generator = TimelineThumbnailGenerator()

    try:
        # Get timeline data
        timeline_data = generator.get_timeline_thumbnails(
            video_id=video.id,
            video_path=video.file_path,
            count=count
        )

        if timeline_data is None:
            raise HTTPException(status_code=500, detail="Failed to get timeline data")

        # Find closest thumbnail
        closest_thumbnail = generator.get_thumbnail_at_time(timeline_data, time)

        if closest_thumbnail is None:
            raise HTTPException(status_code=404, detail="No thumbnail found for specified time")

        return JSONResponse({
            "video_id": video.id,
            "requested_time": time,
            "thumbnail": closest_thumbnail
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting thumbnail: {str(e)}")

@router.delete("/cache/cleanup")
async def cleanup_timeline_cache(
    max_age_days: int = Query(default=7, ge=1, le=30)
):
    """Clean up old timeline cache files"""
    generator = TimelineThumbnailGenerator()

    try:
        cleaned_count = generator.cleanup_old_cache(max_age_days)

        return JSONResponse({
            "message": f"Cleaned up {cleaned_count} old cache entries",
            "max_age_days": max_age_days
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during cleanup: {str(e)}")

@router.get("/cache/stats")
async def get_cache_stats():
    """Get cache statistics"""
    generator = TimelineThumbnailGenerator()

    try:
        stats = generator.get_cache_stats()
        return JSONResponse(stats)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting cache stats: {str(e)}")