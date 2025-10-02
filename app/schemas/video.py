from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class VideoBase(BaseModel):
    title: str
    description: Optional[str] = None

class VideoCreate(VideoBase):
    pass

class VideoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

class VideoResponse(VideoBase):
    id: int
    filename: str
    file_size: Optional[int] = None
    duration: Optional[int] = None
    width: Optional[int] = None
    height: Optional[int] = None
    fps: Optional[str] = None
    format: Optional[str] = None
    thumbnail_path: Optional[str] = None
    views: int = 0
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class VideoViewCreate(BaseModel):
    video_id: int
    watch_time: Optional[int] = 0
    completed: Optional[bool] = False

class VideoViewResponse(BaseModel):
    id: int
    video_id: int
    user_id: Optional[int] = None
    watch_time: int
    completed: bool
    created_at: datetime

    class Config:
        from_attributes = True