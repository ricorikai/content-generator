from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional


class ImageProvider(str, Enum):
    openai = "openai"
    stability = "stability"
    replicate = "replicate"


class VideoProvider(str, Enum):
    replicate = "replicate"


class ImageSize(str, Enum):
    square = "1024x1024"
    landscape = "1792x1024"
    portrait = "1024x1792"


class ImageRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000)
    provider: ImageProvider = ImageProvider.openai
    size: ImageSize = ImageSize.square
    num_images: int = Field(default=1, ge=1, le=4)
    negative_prompt: Optional[str] = None


class ImageResponse(BaseModel):
    provider: str
    prompt: str
    images: list[str]  # URLs or base64 strings


class VideoRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=2000)
    provider: VideoProvider = VideoProvider.replicate
    duration_seconds: int = Field(default=4, ge=1, le=16)
    negative_prompt: Optional[str] = None


class VideoResponse(BaseModel):
    provider: str
    prompt: str
    video_url: str
