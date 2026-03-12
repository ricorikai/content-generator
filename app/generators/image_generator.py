import os
import httpx
from openai import AsyncOpenAI
from app.config import settings
from app.models.schemas import ImageRequest, ImageResponse, ImageProvider


async def generate_with_openai(request: ImageRequest) -> list[str]:
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    response = await client.images.generate(
        model="dall-e-3",
        prompt=request.prompt,
        size=request.size.value,
        n=1,  # DALL-E 3 only supports n=1
        response_format="url",
    )
    return [img.url for img in response.data]


async def generate_with_stability(request: ImageRequest) -> list[str]:
    url = "https://api.stability.ai/v2beta/stable-image/generate/core"
    headers = {
        "Authorization": f"Bearer {settings.stability_api_key}",
        "Accept": "application/json",
    }
    width, height = request.size.value.split("x")
    payload = {
        "prompt": request.prompt,
        "output_format": "png",
        "width": int(width),
        "height": int(height),
    }
    if request.negative_prompt:
        payload["negative_prompt"] = request.negative_prompt

    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(url, headers=headers, data=payload)
        response.raise_for_status()
        data = response.json()
        # Returns base64-encoded image
        return [f"data:image/png;base64,{data['image']}"]


async def generate_with_replicate(request: ImageRequest) -> list[str]:
    import replicate
    os.environ["REPLICATE_API_TOKEN"] = settings.replicate_api_token

    width, height = request.size.value.split("x")
    output = await replicate.async_run(
        "stability-ai/sdxl:39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",
        input={
            "prompt": request.prompt,
            "negative_prompt": request.negative_prompt or "",
            "width": int(width),
            "height": int(height),
            "num_outputs": request.num_images,
        },
    )
    return list(output)


async def generate_image(request: ImageRequest) -> ImageResponse:
    if request.provider == ImageProvider.openai:
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is not configured")
        images = await generate_with_openai(request)

    elif request.provider == ImageProvider.stability:
        if not settings.stability_api_key:
            raise ValueError("STABILITY_API_KEY is not configured")
        images = await generate_with_stability(request)

    elif request.provider == ImageProvider.replicate:
        if not settings.replicate_api_token:
            raise ValueError("REPLICATE_API_TOKEN is not configured")
        images = await generate_with_replicate(request)

    else:
        raise ValueError(f"Unknown provider: {request.provider}")

    return ImageResponse(
        provider=request.provider.value,
        prompt=request.prompt,
        images=images,
    )
