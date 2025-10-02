import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.core.config import settings

router = APIRouter()

@router.get("/{filename}")
async def get_thumbnail(filename: str):
    """Serve thumbnail images"""
    thumbnail_path = os.path.join(settings.UPLOAD_PATH, 'thumbnails', filename)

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