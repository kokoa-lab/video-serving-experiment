from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, BigInteger, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base

class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(BigInteger)
    duration = Column(Integer)  # in seconds
    width = Column(Integer)  # video width
    height = Column(Integer)  # video height
    fps = Column(String(20))  # frame rate
    format = Column(String(50))  # video format
    thumbnail_path = Column(String(500))  # main thumbnail
    views = Column(Integer, default=0)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="videos")

class VideoView(Base):
    __tablename__ = "video_views"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    watch_time = Column(Integer, default=0)  # in seconds
    completed = Column(Integer, default=0)  # boolean: 0 or 1
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    video = relationship("Video")
    user = relationship("User")