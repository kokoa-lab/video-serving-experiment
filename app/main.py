from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.videos import router as videos_router
from app.api.streaming import router as streaming_router
from app.api.thumbnails import router as thumbnails_router
from app.api.timeline_thumbnails import router as timeline_thumbnails_router
from app.core.config import settings

app = FastAPI(
    title="Video Serving Server",
    description="A FastAPI-based video streaming platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Increase request size limit for large video uploads
app.router.max_request_size = settings.MAX_UPLOAD_SIZE

app.include_router(auth_router, prefix="/api/auth", tags=["authentication"])
app.include_router(videos_router, prefix="/api/videos", tags=["videos"])
app.include_router(streaming_router, prefix="/api/stream", tags=["streaming"])
app.include_router(thumbnails_router, prefix="/api/thumbnails", tags=["thumbnails"])
app.include_router(timeline_thumbnails_router, prefix="/api/timeline-thumbnails", tags=["timeline-thumbnails"])

@app.get("/")
async def root():
    return {"message": "Video Serving Server API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}