"""Proxy server for PhoWhisper STT API — hides bearer token from frontend."""

import os

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, File, Query, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

API_URL = os.getenv("PHOWHISPER_API_URL", "http://172.16.20.50:8765")
API_TOKEN = os.getenv("PHOWHISPER_API_TOKEN", "")
PORT = int(os.getenv("PORT", "7749"))

app = FastAPI(title="PhoWhisper STT Demo")


@app.get("/")
async def index():
    return FileResponse("static/index.html")


@app.get("/api/health")
async def health():
    """Proxy health check to upstream API."""
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            f"{API_URL}/health",
            headers={"Authorization": f"Bearer {API_TOKEN}"},
        )
        return resp.json()


@app.post("/api/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    language: str = Query("vi", description="Language code"),
    beam_size: int = Query(5, description="Beam size for decoding"),
    word_timestamps: bool = Query(False, description="Include word-level timestamps"),
):
    """Proxy transcribe request to upstream PhoWhisper API."""
    content = await file.read()

    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(
            f"{API_URL}/transcribe",
            headers={"Authorization": f"Bearer {API_TOKEN}"},
            params={
                "language": language,
                "beam_size": beam_size,
                "word_timestamps": str(word_timestamps).lower(),
            },
            files={"file": (file.filename, content, file.content_type)},
        )
        return resp.json()


# Serve static files (must be after API routes)
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=PORT)
