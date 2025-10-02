import os
import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import UploadFile, HTTPException, status

from app.models.video import Video, VideoView
from app.schemas.video import VideoCreate, VideoUpdate
from app.core.config import settings
from app.services.thumbnail import ThumbnailGenerator, get_thumbnail_path

def get_video(db: Session, video_id: int):
    return db.query(Video).filter(Video.id == video_id).first()

def get_videos(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Video).offset(skip).limit(limit).all()

def get_user_videos(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(Video).filter(Video.user_id == user_id).offset(skip).limit(limit).all()

def create_video(db: Session, video: VideoCreate, user_id: int, file: UploadFile):
    # Generate unique filename
    file_extension = file.filename.split('.')[-1]
    unique_filename = f"{uuid.uuid4().hex}.{file_extension}"
    file_path = os.path.join(settings.UPLOAD_PATH, unique_filename)

    # Save file
    os.makedirs(settings.UPLOAD_PATH, exist_ok=True)
    with open(file_path, "wb") as buffer:
        content = file.file.read()
        buffer.write(content)

    # Create video record first
    db_video = Video(
        title=video.title,
        description=video.description,
        filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        user_id=user_id
    )
    db.add(db_video)
    db.commit()
    db.refresh(db_video)

    # Process video and generate thumbnails
    try:
        thumbnail_generator = ThumbnailGenerator()

        # Extract video information
        video_info = thumbnail_generator.extract_video_info(file_path)

        # Update video with extracted info
        if video_info:
            db_video.duration = int(video_info.get('duration', 0))
            db_video.width = video_info.get('width')
            db_video.height = video_info.get('height')
            db_video.fps = str(video_info.get('fps', ''))
            db_video.format = video_info.get('format')

        # Generate main thumbnail
        thumbnail_dir = os.path.join(settings.UPLOAD_PATH, 'thumbnails')
        main_thumbnail = thumbnail_generator.generate_main_thumbnail(
            file_path, thumbnail_dir, db_video.id
        )

        if main_thumbnail:
            db_video.thumbnail_path = main_thumbnail

        # Generate multiple thumbnails for preview
        thumbnail_generator.generate_multiple_thumbnails(
            file_path, thumbnail_dir, db_video.id, count=5
        )

        db.commit()
        db.refresh(db_video)

    except Exception as e:
        print(f"Error processing video {db_video.id}: {e}")
        # Video upload succeeds even if thumbnail generation fails

    return db_video

def update_video(db: Session, video_id: int, video: VideoUpdate, user_id: int):
    db_video = db.query(Video).filter(Video.id == video_id, Video.user_id == user_id).first()
    if not db_video:
        raise HTTPException(status_code=404, detail="Video not found")

    update_data = video.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_video, field, value)

    db.commit()
    db.refresh(db_video)
    return db_video

def delete_video(db: Session, video_id: int, user_id: int):
    db_video = db.query(Video).filter(Video.id == video_id, Video.user_id == user_id).first()
    if not db_video:
        raise HTTPException(status_code=404, detail="Video not found")

    # Delete related video views first to avoid foreign key constraint
    db.query(VideoView).filter(VideoView.video_id == video_id).delete()

    # Delete video file
    if os.path.exists(db_video.file_path):
        os.remove(db_video.file_path)

    # Delete thumbnail files
    if db_video.thumbnail_path:
        thumbnail_dir = os.path.join(settings.UPLOAD_PATH, 'thumbnails')
        # Delete main thumbnail
        main_thumb_path = os.path.join(thumbnail_dir, db_video.thumbnail_path)
        if os.path.exists(main_thumb_path):
            os.remove(main_thumb_path)

        # Delete multiple thumbnails (pattern: video_{id}_thumb_*)
        import glob
        thumbnail_pattern = os.path.join(thumbnail_dir, f"video_{video_id}_thumb_*")
        for thumb_file in glob.glob(thumbnail_pattern):
            if os.path.exists(thumb_file):
                os.remove(thumb_file)

    # Delete video record
    db.delete(db_video)
    db.commit()
    return {"message": "Video deleted successfully"}

def record_video_view(db: Session, video_id: int, user_id: Optional[int] = None, watch_time: int = 0):
    # Increment view count
    db_video = db.query(Video).filter(Video.id == video_id).first()
    if not db_video:
        raise HTTPException(status_code=404, detail="Video not found")

    db_video.views += 1

    # Record view
    db_view = VideoView(
        video_id=video_id,
        user_id=user_id,
        watch_time=watch_time
    )
    db.add(db_view)
    db.commit()
    db.refresh(db_video)
    return db_video