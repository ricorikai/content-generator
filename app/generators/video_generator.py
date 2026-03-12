import os
from app.config import settings
from app.models.schemas import VideoRequest, VideoResponse, VideoProvider


async def generate_with_replicate(request: VideoRequest) -> str:
    import replicate
    os.environ["REPLICATE_API_TOKEN"] = settings.replicate_api_token

    # Using Stable Video Diffusion via Replicate
    output = await replicate.async_run(
        "anotherjesse/zeroscope-v2-xl:9f747673945c62801b13b84701c783929c0ee784e4748ec062204894dda1a351",
        input={
            "prompt": request.prompt,
            "negative_prompt": request.negative_prompt or "low quality, worst quality",
            "num_frames": min(request.duration_seconds * 8, 24),
            "fps": 8,
            "width": 1024,
            "height": 576,
        },
    )
    # output is a URL to the generated video
    return str(output)


async def generate_video(request: VideoRequest) -> VideoResponse:
    if request.provider == VideoProvider.replicate:
        if not settings.replicate_api_token:
            raise ValueError("REPLICATE_API_TOKEN is not configured")
        video_url = await generate_with_replicate(request)

    else:
        raise ValueError(f"Unknown provider: {request.provider}")

    return VideoResponse(
        provider=request.provider.value,
        prompt=request.prompt,
        video_url=video_url,
    )
