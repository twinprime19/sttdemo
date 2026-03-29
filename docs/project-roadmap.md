# Project Roadmap — PhoWhisper STT Demo

**Last updated:** 2026-03-29

---

## Current State

**Version:** 1.0 (demo)
**Status:** Feature complete for basic use case

### What works
- Microphone recording (WebM/Opus) → transcription
- Audio file upload → transcription
- API health status indicator
- Session transcription history (in-memory)
- Bearer token proxying (credentials hidden from browser)
- Dark-theme single-page UI

### Known limitations
- No user authentication on proxy (open to anyone with network access)
- Health check runs once on load (no reconnect/retry)
- Frontend hardcodes `language=vi` (no language selector)
- `beam_size` and `word_timestamps` not exposed in UI
- Transcription history lost on page refresh (no persistence)
- No upload progress indicator for large files
- No maximum recording duration limit
- No error recovery UI (just shows error text)

---

## Potential Improvements

### High value / low effort

| Item | Description |
|---|---|
| Periodic health polling | Re-check `/api/health` every 30s, show reconnecting state |
| Copy button | One-click copy of transcription result to clipboard |
| Max recording limit | Auto-stop at 5min to prevent runaway recordings |
| Upload drag-and-drop | Drop zone for audio files instead of click-only |
| Better error messages | Map HTTP status codes to user-friendly descriptions |

### Medium effort

| Item | Description |
|---|---|
| Language selector | Expose `language` param in UI (vi, en, auto) |
| Advanced options panel | Collapsible panel for `beam_size`, `word_timestamps` |
| Export history | Download session history as `.txt` or `.json` |
| Persistent history | `localStorage` for history across page refreshes |
| Upload progress | Show file upload progress via `XMLHttpRequest` |
| Proxy auth | Simple API key or HTTP Basic Auth on the proxy itself |

### Higher effort / future scope

| Item | Description |
|---|---|
| Word-level timestamps UI | Highlight words as they're spoken (uses `word_timestamps=true`) |
| Waveform visualization | Display audio waveform during recording using Web Audio API analyser |
| Streaming transcription | Chunked upload + streaming response if upstream supports it |
| Docker deployment | `Dockerfile` + `docker-compose.yml` for portable deployment |
| HTTPS support | Caddy/nginx reverse proxy config with TLS |
| Multi-user sessions | Session isolation if deployed as shared service |
| Segment display | Show segment-level timestamps from response `segments` array |

---

## Non-Goals

These are out of scope and should not be added to this repo:

- Training or fine-tuning models
- Managing the upstream PhoWhisper API
- Multi-tenant SaaS features
- Mobile native app
- Real-time streaming STT (would require upstream API changes)

---

## Milestone Tracker

| Milestone | Status | Notes |
|---|---|---|
| Basic proxy + UI | Done | v1.0 |
| File upload support | Done | v1.0 |
| Session history | Done | v1.0 |
| Health indicator | Done | v1.0 |
| Persistent history | Not started | localStorage |
| Advanced params UI | Not started | beam_size, word_timestamps |
| Docker packaging | Not started | — |
| Proxy authentication | Not started | — |
