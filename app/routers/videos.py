from fastapi import APIRouter, HTTPException
from app.models.schemas import VideoRequest, VideoResponse
from app.generators.video_generator import generate_video

router = APIRouter(prefix="/videos", tags=["videos"])


@router.post("/generate", response_model=VideoResponse)
async def create_video(request: VideoRequest):
    try:
        return await generate_video(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")
