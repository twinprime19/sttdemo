# Project Overview & PDR — PhoWhisper STT Demo

## Overview

Lightweight web demo for Vietnamese Speech-to-Text using VinAI's PhoWhisper-large model. Single-page app backed by a thin FastAPI proxy that hides the upstream API token from the browser.

**Status:** Functional demo / internal tool
**Last updated:** 2026-03-29

---

## Purpose

Provide a browser-based interface to test and use the PhoWhisper-large transcription API without exposing the bearer token to clients or requiring any client-side configuration.

---

## Target Users

- Developers evaluating PhoWhisper-large for integration
- Internal users needing quick Vietnamese audio transcription
- QA teams testing upstream PhoWhisper API behavior

---

## Key Features

| Feature | Description |
|---|---|
| Microphone recording | Web Audio API, WebM/Opus format, toggle start/stop |
| File upload | Accepts wav, mp3, m4a, flac, ogg, webm |
| Transcription display | Full text result with processing time and audio duration |
| Session history | In-memory list of past transcriptions (prepended, newest first) |
| API status indicator | Live health check dot (green/red) with model + device info |
| Dark theme | Fixed dark UI, no toggle |
| Token proxying | Bearer token never sent to browser |

---

## Product Development Requirements

### Functional Requirements

| ID | Requirement | Status |
|---|---|---|
| FR-01 | User can record audio from microphone | Done |
| FR-02 | User can upload an audio file | Done |
| FR-03 | Transcription result displayed after submission | Done |
| FR-04 | API availability shown on page load | Done |
| FR-05 | Session history of transcriptions shown | Done |
| FR-06 | Bearer token hidden from browser | Done |

### Non-Functional Requirements

| ID | Requirement | Note |
|---|---|---|
| NFR-01 | No build tools required | Vanilla JS only |
| NFR-02 | Proxy timeout: 120s for transcribe, 10s for health | Configured in server.py |
| NFR-03 | Single file frontend (index.html) | No bundler, no deps |
| NFR-04 | Environment-based config only | .env file |

### Out of Scope

- User authentication / sessions
- Persistent storage of transcriptions
- Multiple language support (frontend hardcodes `language=vi`)
- Word-level timestamp display (parameter exists but not surfaced in UI)
- Mobile-native app

---

## Acceptance Criteria

- Recording starts/stops on button click and auto-submits to `/api/transcribe`
- File upload triggers transcription immediately on file selection
- Health dot shows green when upstream API returns `{"status":"ok"}`
- Transcription text and metadata (duration, processing time) display correctly
- Proxy forwards all query params to upstream without modification
- No bearer token visible in browser network tab

---

## Dependencies

| Dependency | Version | Role |
|---|---|---|
| fastapi | latest | HTTP framework |
| uvicorn | latest | ASGI server |
| httpx | latest | Async HTTP client for proxying |
| python-multipart | latest | Multipart form parsing |
| python-dotenv | latest | .env loading |
| PhoWhisper API | external | Upstream transcription service (CUDA) |
