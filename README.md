# AI Image & Video Generator

A FastAPI-based backend for generating images and videos using multiple AI providers.

## Supported Providers

| Provider | Images | Videos |
|----------|--------|--------|
| OpenAI (DALL-E 3) | ✅ | ❌ |
| Stability AI | ✅ | ❌ |
| Replicate (SDXL / Zeroscope) | ✅ | ✅ |

## Setup

1. **Clone and install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

3. **Run the server:**
   ```bash
   uvicorn main:app --reload
   ```

4. **Open the interactive API docs:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## API Endpoints

### Generate an Image
```
POST /images/generate
```
```json
{
  "prompt": "A futuristic city at sunset",
  "provider": "openai",
  "size": "1024x1024",
  "num_images": 1
}
```

**Providers:** `openai` | `stability` | `replicate`
**Sizes:** `1024x1024` | `1792x1024` | `1024x1792`

---

### Generate a Video
```
POST /videos/generate
```
```json
{
  "prompt": "A spaceship flying through a galaxy",
  "provider": "replicate",
  "duration_seconds": 4
}
```

## Project Structure

```
content-generator/
├── main.py                  # FastAPI app entry point
├── requirements.txt
├── .env.example
├── app/
│   ├── config.py            # Settings loaded from .env
│   ├── models/
│   │   └── schemas.py       # Pydantic request/response models
│   ├── generators/
│   │   ├── image_generator.py
│   │   └── video_generator.py
│   └── routers/
│       ├── images.py        # /images routes
│       └── videos.py        # /videos routes
└── outputs/                 # Local output storage (gitignored)
```
