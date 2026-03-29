# Code Standards — PhoWhisper STT Demo

**Last updated:** 2026-03-29

---

## Python (server.py)

### Style
- PEP 8 conventions; no linter config present (small codebase)
- Module docstring at top of file describing purpose
- Docstrings on each route function (single-line)
- Blank lines between route definitions

### Naming
- Constants: `UPPER_SNAKE_CASE` (`API_URL`, `API_TOKEN`, `PORT`)
- Functions/routes: `snake_case` (`async def health`, `async def transcribe`)
- FastAPI app: `app` (lowercase)

### Async patterns
- All route handlers are `async def`
- HTTP client: `httpx.AsyncClient` with `async with` context manager — client created per request, not shared
- File content read with `await file.read()` before forwarding

### Error handling
- No explicit try/except in route handlers — upstream errors propagate as-is (upstream JSON returned verbatim including error responses)
- FastAPI handles validation errors automatically via Pydantic

### Route ordering
- API routes registered before `app.mount()` — critical for `/api/*` to take priority over static files

### Environment config
- All config via `os.getenv()` with defaults
- `load_dotenv()` called at module level before config reads
- No config object/class — direct module-level constants

### Dependencies
- No pinned versions in `requirements.txt` — acceptable for demo/internal tool
- Minimal dependency set: only what is directly used

---

## HTML/CSS (static/index.html)

### Structure
- Single file: `<style>` in `<head>`, `<script>` at end of `<body>`
- No external CSS frameworks, no external JS libraries
- `lang="vi"` on `<html>` element

### CSS conventions
- CSS custom properties (variables) defined on `:root` for all theme values
- BEM-like class naming: block (`record-btn`), modifier (`record-btn.recording`)
- State classes toggled via JS: `.active`, `.online`, `.offline`, `.visible`, `.recording`, `.placeholder`
- Transitions on interactive elements: `transition: all 0.2s`
- `box-sizing: border-box` applied globally via `*` selector

### CSS naming (kebab-case)
| Pattern | Example |
|---|---|
| Component | `.record-btn`, `.upload-btn`, `.status-bar` |
| Element | `.results-text`, `.results-meta`, `.results-header` |
| State modifier | `.recording`, `.active`, `.online`, `.offline`, `.visible`, `.placeholder` |

### JavaScript conventions
- All DOM refs declared at top of script block as `const`
- State vars declared as `let` after DOM refs
- Functions named with camelCase verbs: `checkHealth`, `startTimer`, `stopTimer`, `transcribe`, `addHistory`, `escapeHtml`
- Event listeners attached directly (no event delegation)
- `async/await` for all fetch calls
- `try/catch/finally` in `transcribe()` — spinner always removed in `finally`
- `performance.now()` for elapsed timing

### Security
- `escapeHtml()` used for all user-derived text inserted into DOM (`addHistory`)
- Implementation uses `div.textContent = s; return div.innerHTML` — safe DOM-based escaping
- No `innerHTML` with raw user data

### Accepted formats (file input)
```
accept="audio/*,.wav,.mp3,.m4a,.flac,.ogg,.webm"
```

---

## General Conventions

### File organization
- Static assets under `static/` directory
- Single entry point: `server.py`
- No subdirectory nesting beyond `static/`

### Configuration
- All secrets and URLs in `.env` (never hardcoded in committed files)
- `.env.example` committed as template; `.env` gitignored

### No build tooling
- No package.json, no webpack, no transpilation
- Frontend ships as-is from `static/`

### Commit hygiene (convention, not enforced)
- Conventional commits: `feat:`, `fix:`, `chore:`, `docs:`
- No AI references in commit messages

---

## What NOT to Do

- Do not import unused packages
- Do not add frontend JS framework (React, Vue, etc.) — keep vanilla
- Do not share `httpx.AsyncClient` across requests (auth token isolation)
- Do not log or expose `API_TOKEN` in responses or console
- Do not use `innerHTML` with unsanitized user content
- Do not mount static files before API routes
