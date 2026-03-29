# Codebase Summary — PhoWhisper STT Demo

**Last updated:** 2026-03-29
**Total LOC:** ~869

---

## Repository Structure

```
STT-PhoWhisper/
├── server.py              # FastAPI proxy server (66 LOC)
├── static/
│   └── index.html         # Single-page frontend (467 LOC)
├── requirements.txt       # Python dependencies (5 LOC)
├── .env.example           # Environment variable template (3 LOC)
├── .env                   # Local config (gitignored)
└── README.md              # Setup guide (55 LOC)
```

---

## File-by-File Summary

### `server.py`

FastAPI application acting as a reverse proxy. Responsibilities:
- Loads config from `.env` (`PHOWHISPER_API_URL`, `PHOWHISPER_API_TOKEN`, `PORT`)
- Serves `static/index.html` at `GET /`
- Proxies `GET /api/health` → upstream `GET /health`
- Proxies `POST /api/transcribe` → upstream `POST /transcribe`
  - Accepts `UploadFile` + query params (`language`, `beam_size`, `word_timestamps`)
  - Forwards file as multipart, injects `Authorization: Bearer <token>` header
  - Returns upstream JSON response verbatim
- Mounts `static/` directory for static asset serving (after API routes)
- Entry point: `uvicorn.run(app, host="0.0.0.0", port=PORT)`

Key constants:
```python
API_URL   = os.getenv("PHOWHISPER_API_URL", "http://172.16.20.50:8765")
API_TOKEN = os.getenv("PHOWHISPER_API_TOKEN", "")
PORT      = int(os.getenv("PORT", "7749"))
```

Timeouts: 10s for health check, 120s for transcribe.

---

### `static/index.html`

Self-contained single-page application. No external dependencies, no build step.

**Structure:**
- `<head>` — CSS custom properties (dark theme vars), component styles
- `<body>` — HTML layout: header, status bar, record section, upload section, results panel, history list
- `<script>` — All JavaScript inline

**JavaScript modules (logical sections):**

| Section | Description |
|---|---|
| DOM refs | `getElementById` calls for all interactive elements |
| State vars | `mediaRecorder`, `audioChunks`, `recording`, `timerInterval`, `startTime` |
| `checkHealth()` | `fetch('/api/health')` on load; updates status dot + text |
| `startTimer()` / `stopTimer()` | Interval-based MM:SS display during recording |
| Record button handler | Requests mic via `getUserMedia`, creates `MediaRecorder` (webm/opus), toggles state |
| `MediaRecorder.onstop` | Assembles `Blob`, calls `transcribe(blob, 'recording.webm')` |
| Upload handler | File input change → `transcribe(file, file.name)` |
| `transcribe(blob, filename)` | `FormData` POST to `/api/transcribe?language=vi`, renders result + meta |
| `addHistory(text, elapsed)` | Prepends history item with escaped text and time |
| `escapeHtml(s)` | XSS-safe text escaping via DOM textContent trick |

**CSS design tokens:**
```css
--bg: #0f1117          /* page background */
--surface: #1a1d27     /* card/panel background */
--border: #2a2d3a      /* borders */
--primary: #6c63ff     /* accent/buttons */
--text: #e4e4e7        /* body text */
--text-muted: #8b8d97  /* secondary text */
--red: #ef4444         /* recording indicator, errors */
--green: #22c55e       /* online status */
```

---

### `requirements.txt`

```
fastapi
uvicorn
httpx
python-multipart
python-dotenv
```

No pinned versions. Install into a virtualenv.

---

### `.env.example`

```
PHOWHISPER_API_URL=http://172.16.20.50:8765
PHOWHISPER_API_TOKEN=your-bearer-token-here
PORT=7749
```

---

## Data Flow

```
1. Page load
   Browser → GET / → server.py → FileResponse(static/index.html)

2. Health check (on page load)
   Browser → GET /api/health
   server.py → GET {API_URL}/health  [Bearer token injected]
   ← {"status":"ok","model":"PhoWhisper-large","device":"cuda"}
   Browser updates status dot to green

3. Recording flow
   User clicks record → getUserMedia() → MediaRecorder(webm/opus)
   User clicks stop → onstop assembles Blob → transcribe()

4. Upload flow
   User selects file → change event → transcribe()

5. Transcription
   transcribe() → POST /api/transcribe?language=vi  [FormData: file]
   server.py → POST {API_URL}/transcribe  [Bearer token injected, params forwarded]
   ← {"text":"...","segments":[...],"language":"vi","language_probability":0.99,"duration":5.2}
   Browser renders text + meta, appends to history
```

---

## Notable Implementation Details

- Static files mounted **after** API routes — prevents `/static/*` from shadowing `/api/*`
- `word_timestamps` forwarded as lowercase string (`"true"`/`"false"`) to upstream
- `escapeHtml` uses DOM API instead of regex — safe against XSS in history items
- Recording uses `audio/webm;codecs=opus` — broad browser support, efficient compression
- `MediaRecorder.start(100)` — 100ms timeslices for streaming chunk collection
- `performance.now()` used for client-side elapsed timing (not server round-trip)
- Health check runs once on page load, not on interval
