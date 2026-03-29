# PhoWhisper STT Demo

Simple web UI for Vietnamese Speech-to-Text using [VinAI's PhoWhisper](https://huggingface.co/vinai/PhoWhisper-large) model.

Record from your microphone or upload an audio file — get Vietnamese transcription instantly.

## Quick Start

```bash
# 1. Install dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env with your API URL and token

# 3. Run
python server.py
```

Open **http://localhost:7749** in your browser.

## Architecture

```
Browser (mic/upload) → Proxy Server (:7749) → PhoWhisper API (:8765)
```

- **Frontend**: Vanilla HTML/CSS/JS with Web Audio API for recording
- **Proxy**: FastAPI server hides bearer token, handles CORS
- **Upstream**: PhoWhisper-large running on CUDA

## Configuration

| Env Variable | Default | Description |
|---|---|---|
| `PHOWHISPER_API_URL` | `http://172.16.20.50:8765` | Upstream PhoWhisper API |
| `PHOWHISPER_API_TOKEN` | — | Bearer token for API auth |
| `PORT` | `7749` | Local proxy server port |

## API Endpoints (Proxy)

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Serves the web UI |
| `/api/health` | GET | Proxied health check |
| `/api/transcribe` | POST | Proxied transcription (multipart/form-data) |

## Tech Stack

- Python 3 + FastAPI + httpx
- Vanilla HTML/CSS/JS (no build tools)
- PhoWhisper-large (VinAI) — fine-tuned Whisper for Vietnamese
