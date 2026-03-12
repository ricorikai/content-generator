from fastapi import APIRouter, HTTPException
from app.models.schemas import ImageRequest, ImageResponse
from app.generators.image_generator import generate_image

router = APIRouter(prefix="/images", tags=["images"])


@router.post("/generate", response_model=ImageResponse)
async def create_image(request: ImageRequest):
    try:
        return await generate_image(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")
