# System Architecture — PhoWhisper STT Demo

**Last updated:** 2026-03-29

---

## Overview

Three-layer architecture: browser frontend → FastAPI proxy → PhoWhisper inference API.

The proxy layer exists solely to inject the bearer token server-side, keeping credentials out of the browser.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  Browser                                                     │
│                                                              │
│  static/index.html (vanilla HTML/CSS/JS)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │ Mic Recording│  │ File Upload  │  │ Health Status Bar │  │
│  │ Web Audio API│  │ <input file> │  │ GET /api/health   │  │
│  └──────┬───────┘  └──────┬───────┘  └─────────┬─────────┘  │
│         │                 │                    │             │
│         └────────┬────────┘                   │             │
│                  │ POST /api/transcribe        │             │
│                  │ FormData: file              │             │
└──────────────────┼─────────────────────────────┼────────────┘
                   │                             │
                   ▼                             ▼
┌─────────────────────────────────────────────────────────────┐
│  FastAPI Proxy  (server.py)  :7749                          │
│                                                              │
│  GET  /              → FileResponse(static/index.html)       │
│  GET  /api/health    → proxy → upstream /health              │
│  POST /api/transcribe → proxy → upstream /transcribe         │
│  /static/*           → StaticFiles(directory="static")       │
│                                                              │
│  Injects: Authorization: Bearer {PHOWHISPER_API_TOKEN}       │
│  Forwards: language, beam_size, word_timestamps params       │
│  Forwards: multipart file as-is                              │
└───────────────────────────┬─────────────────────────────────┘
                            │  HTTP (internal network)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  PhoWhisper API  :8765  (external / CUDA server)            │
│                                                              │
│  GET  /health     → {"status":"ok","model":"...","device":"cuda"} │
│  POST /transcribe → {"text":"...","segments":[...],...}      │
│                                                              │
│  Model: PhoWhisper-large (VinAI)                             │
│  GPU: CUDA                                                   │
│  Auth: Bearer token                                          │
└─────────────────────────────────────────────────────────────┘
```

---

## Component Descriptions

### Browser Frontend (`static/index.html`)

- Vanilla HTML/CSS/JS, no dependencies, no build step
- Communicates only with proxy (`/api/*`) — never directly with upstream
- **Web Audio API** (`getUserMedia` + `MediaRecorder`) for mic capture
- Recording format: `audio/webm;codecs=opus`
- State managed in JS variables (`mediaRecorder`, `recording`, `audioChunks`)
- XSS protection via DOM-based `escapeHtml()` for history items

### Proxy Server (`server.py`)

- FastAPI + uvicorn, async throughout
- Single responsibility: credential injection + request forwarding
- Stateless — no DB, no sessions, no caching
- `httpx.AsyncClient` per request (not pooled) — intentional for simplicity
- Static file serving via `StaticFiles` mount (after API routes)

### Upstream PhoWhisper API (external)

- Managed separately, not part of this repo
- Runs PhoWhisper-large on CUDA GPU
- URL and token configured via `.env`
- Default address: `http://172.16.20.50:8765`

---

## API Contracts

### Proxy Endpoints

#### `GET /`
- Response: `text/html` — serves `static/index.html`

#### `GET /api/health`
- Response: upstream JSON verbatim
```json
{
  "status": "ok",
  "model": "PhoWhisper-large",
  "device": "cuda"
}
```
- Timeout: 10s
- Auth: Bearer token injected by proxy

#### `POST /api/transcribe`
- Request: `multipart/form-data`
  - Field `file`: audio file (any format accepted by upstream)
- Query params:

| Param | Type | Default | Description |
|---|---|---|---|
| `language` | string | `vi` | Language code |
| `beam_size` | int | `5` | Beam search width |
| `word_timestamps` | bool | `false` | Include word-level timestamps |

- Response: upstream JSON verbatim
```json
{
  "text": "transcribed text here",
  "segments": [...],
  "language": "vi",
  "language_probability": 0.99,
  "duration": 5.2
}
```
- Timeout: 120s
- Auth: Bearer token injected by proxy

---

## Upstream PhoWhisper API

#### `GET /health`
- Returns: `{"status":"ok","model":"PhoWhisper-large","device":"cuda"}`

#### `POST /transcribe`
- Request: `multipart/form-data`, field `file`
- Query params: `language`, `beam_size`, `word_timestamps`
- Auth: `Authorization: Bearer <token>`
- Returns: `{text, segments, language, language_probability, duration}`

---

## Model Details

| Property | Value |
|---|---|
| Model | PhoWhisper-large |
| Provider | VinAI |
| Base | OpenAI Whisper (fine-tuned) |
| Parameters | 1.55B |
| Training data | 844h Vietnamese audio |
| Architecture | Encoder-decoder Transformer (seq2seq) |
| Input | 16kHz mono audio, 30s window |
| Primary language | Vietnamese |

---

## Network Topology

```
Internet / LAN
  └── Browser (any port)
        └── :7749  FastAPI Proxy  (this repo)
              └── 172.16.20.50:8765  PhoWhisper API  (CUDA server, internal network)
```

The proxy and upstream API are assumed to be on the same internal network. The browser only needs access to the proxy.

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `PHOWHISPER_API_URL` | `http://172.16.20.50:8765` | Upstream API base URL |
| `PHOWHISPER_API_TOKEN` | `""` | Bearer token for upstream auth |
| `PORT` | `7749` | Port the proxy listens on |

---

## Security Model

- Bearer token stored in `.env`, loaded server-side only
- Token injected per-request by proxy; never returned to browser
- No authentication on the proxy itself (assumes trusted network / local use)
- Frontend applies `escapeHtml()` to all transcription text before DOM insertion
- No persistent data storage — transcription history is in-memory, session-only
