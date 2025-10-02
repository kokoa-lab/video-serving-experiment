from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.auth.routes import get_current_user
from app.schemas.user import UserResponse
from app.schemas.video import VideoCreate, VideoResponse, VideoUpdate
from app.services.video import (
    get_video, get_videos, get_user_videos, create_video,
    update_video, delete_video, record_video_view
)

router = APIRouter()

@router.post("/upload", response_model=VideoResponse)
async def upload_video(
    title: str = Form(...),
    description: str = Form(None),
    file: UploadFile = File(...),
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    video_create = VideoCreate(title=title, description=description)
    return create_video(db=db, video=video_create, user_id=current_user.id, file=file)

@router.get("/", response_model=List[VideoResponse])
async def list_videos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_videos(db, skip=skip, limit=limit)

@router.get("/my-videos", response_model=List[VideoResponse])
async def list_my_videos(
    skip: int = 0,
    limit: int = 100,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_user_videos(db, user_id=current_user.id, skip=skip, limit=limit)

@router.get("/{video_id}", response_model=VideoResponse)
async def get_video_by_id(video_id: int, db: Session = Depends(get_db)):
    video = get_video(db, video_id=video_id)
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return video

@router.put("/{video_id}", response_model=VideoResponse)
async def update_video_by_id(
    video_id: int,
    video: VideoUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_video(db=db, video_id=video_id, video=video, user_id=current_user.id)

@router.delete("/{video_id}")
async def delete_video_by_id(
    video_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return delete_video(db=db, video_id=video_id, user_id=current_user.id)

@router.post("/{video_id}/view")
async def record_view(
    video_id: int,
    watch_time: int = 0,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return record_video_view(db=db, video_id=video_id, user_id=current_user.id, watch_time=watch_time)