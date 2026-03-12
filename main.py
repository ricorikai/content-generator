from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import images, videos

app = FastAPI(
    title="AI Image & Video Generator",
    description="Generate images and videos using OpenAI DALL-E, Stability AI, and Replicate.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(images.router)
app.include_router(videos.router)


@app.get("/")
async def root():
    return {"message": "AI Image & Video Generator API", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "ok"}
