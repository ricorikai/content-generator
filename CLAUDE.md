# CLAUDE.md — AI Assistant Guide for content-generator

This document provides context for AI assistants (Claude and others) working in this repository.

## Project Overview

A **FastAPI-based AI content generation service** that acts as a unified HTTP interface to multiple third-party AI providers for generating images and videos. The service is stateless — no database, no persistent state beyond what is stored to `outputs/` on disk.

**Stack:** Python 3.11+, FastAPI, Pydantic v2, Uvicorn, httpx, AsyncOpenAI SDK, Replicate SDK, Stability AI REST API.

---

## Repository Structure

```
content-generator/
├── main.py                    # FastAPI app factory, CORS middleware, router registration
├── requirements.txt           # All Python dependencies (pinned versions)
├── .env.example               # Template for required environment variables
├── .gitignore
├── README.md
└── app/
    ├── config.py              # pydantic_settings Settings class; single `settings` singleton
    ├── models/
    │   └── schemas.py         # All Pydantic request/response models and Enum types
    ├── routers/
    │   ├── images.py          # POST /images/generate
    │   └── videos.py          # POST /videos/generate
    └── generators/
        ├── image_generator.py # Provider dispatch + per-provider async functions
        └── video_generator.py # Provider dispatch + per-provider async functions
```

### Layer responsibilities

| Layer | Location | Responsibility |
|---|---|---|
| Entry point | `main.py` | App creation, middleware, router inclusion |
| Config | `app/config.py` | Environment variable loading via `pydantic_settings` |
| Schemas | `app/models/schemas.py` | Request/response validation, Enum definitions |
| Routers | `app/routers/` | HTTP routing, error translation (ValueError → 400, Exception → 500) |
| Generators | `app/generators/` | Provider dispatch logic and actual API calls |

---

## Environment Variables

Copy `.env.example` to `.env` and populate the relevant keys. Only keys for the providers you intend to use are required.

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | Required for the `openai` image provider (DALL-E 3) |
| `STABILITY_API_KEY` | Required for the `stability` image provider |
| `REPLICATE_API_TOKEN` | Required for the `replicate` image and video providers |
| `OUTPUT_DIR` | Directory for any locally saved outputs (default: `outputs`) |

`app/config.py` exposes these as a `settings` singleton imported throughout the app. All keys default to `""` and are validated at request-time inside the generator functions.

---

## Development Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in API keys
uvicorn main:app --reload
```

API docs are available at `http://localhost:8000/docs` (Swagger UI) and `http://localhost:8000/redoc`.

---

## API Reference

### Image Generation

```
POST /images/generate
```

Request body (`ImageRequest`):

| Field | Type | Default | Constraints |
|---|---|---|---|
| `prompt` | `str` | required | 1–4000 chars |
| `provider` | `"openai" \| "stability" \| "replicate"` | `"openai"` | |
| `size` | `"1024x1024" \| "1792x1024" \| "1024x1792"` | `"1024x1024"` | |
| `num_images` | `int` | `1` | 1–4 (DALL-E 3 always returns 1 regardless) |
| `negative_prompt` | `str \| null` | `null` | Optional; ignored by OpenAI provider |

Response (`ImageResponse`): `{ provider, prompt, images: [url_or_base64, ...] }`

- `openai` → returns temporary CDN URLs
- `stability` → returns `data:image/png;base64,...` strings
- `replicate` (SDXL) → returns CDN URLs

### Video Generation

```
POST /videos/generate
```

Request body (`VideoRequest`):

| Field | Type | Default | Constraints |
|---|---|---|---|
| `prompt` | `str` | required | 1–2000 chars |
| `provider` | `"replicate"` | `"replicate"` | Only Replicate supported |
| `duration_seconds` | `int` | `4` | 1–16 |
| `negative_prompt` | `str \| null` | `null` | Defaults to `"low quality, worst quality"` internally |

Response (`VideoResponse`): `{ provider, prompt, video_url }`

Video uses **Zeroscope v2 XL** on Replicate (`anotherjesse/zeroscope-v2-xl`). Frames = `min(duration_seconds * 8, 24)` at 8 fps, 1024×576.

### Utility Endpoints

- `GET /` → `{ message, docs }`
- `GET /health` → `{ status: "ok" }`

---

## Code Conventions

### Python style

- **snake_case** for functions, variables, module names.
- **PascalCase** for classes and Pydantic models.
- **All I/O is async** — use `async def` and `await` throughout; never use synchronous blocking calls in request handlers.
- Imports for optional heavy SDKs (`replicate`) are done **inside the function** to avoid import-time side effects.

### Error handling pattern

Routers catch two categories:
- `ValueError` → HTTP 400 (bad input / missing config)
- Any other `Exception` → HTTP 500 with the error message forwarded

Generator functions raise `ValueError` for misconfiguration (missing API key) or unsupported provider. Do not raise HTTP exceptions from the generator layer — keep it transport-agnostic.

### Adding a new provider

1. Add the new provider value to the appropriate `Enum` in `app/models/schemas.py`.
2. Add an `async def generate_with_<provider>(request)` function in the relevant generator file.
3. Add a branch in the `generate_image` / `generate_video` dispatch function.
4. Document the new `*_API_KEY` in `.env.example` and in this file.

### Adding a new media type

1. Create `app/models/schemas.py` request/response models following the existing pattern.
2. Create `app/generators/<type>_generator.py` with provider dispatch + per-provider functions.
3. Create `app/routers/<type>s.py` with an `APIRouter`, catch ValueError/Exception, include `response_model`.
4. Register the router in `main.py` with `app.include_router(...)`.

---

## Provider-Specific Notes

### OpenAI (DALL-E 3)
- Model: `dall-e-3`
- `num_images` is ignored — DALL-E 3 only supports `n=1`.
- Returns temporary signed URLs (expire after ~1 hour).
- Does not support `negative_prompt`.

### Stability AI
- Uses the REST API directly (`/v2beta/stable-image/generate/core`) via `httpx` with a 60-second timeout.
- Returns base64-encoded PNG images (`data:image/png;base64,...`).
- Supports `negative_prompt`.

### Replicate (images)
- Model: `stability-ai/sdxl` (pinned SHA `39ed52f2...`).
- Supports `num_images` (1–4) and `negative_prompt`.
- Returns CDN URLs.
- `REPLICATE_API_TOKEN` is set via `os.environ` at call-time (Replicate SDK requirement).

### Replicate (videos)
- Model: `anotherjesse/zeroscope-v2-xl` (pinned SHA `9f747673...`).
- Output is a single video URL string.
- Default negative prompt: `"low quality, worst quality"`.

---

## Testing

There are currently **no tests** in this repository. When adding tests:

- Use `pytest` with `pytest-asyncio` for async test support.
- Use `httpx.AsyncClient` with FastAPI's `TestClient` or `ASGITransport` for endpoint tests.
- Mock external provider calls (OpenAI, httpx, replicate) to avoid real API usage in CI.
- Place tests in a `tests/` directory mirroring the `app/` structure.

---

## No Database / No Auth

This service has no persistence layer and no authentication. All requests are anonymous. If adding auth, use FastAPI's `Depends` pattern with an API key header check, not middleware mutation.

---

## CORS

CORS is configured to allow all origins (`*`), all methods, and all headers. Restrict this before any production deployment.
