# Deployment Guide — PhoWhisper STT Demo

**Last updated:** 2026-03-29

---

## Prerequisites

- Python 3.8+
- Access to a running PhoWhisper API instance (with URL and bearer token)
- Microphone permissions in browser (for recording feature)

---

## Local Setup

```bash
# 1. Clone / navigate to project
cd STT-PhoWhisper

# 2. Create and activate virtualenv
python3 -m venv .venv
source .venv/bin/activate          # macOS/Linux
# .venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env — set PHOWHISPER_API_URL and PHOWHISPER_API_TOKEN
```

---

## Configuration

Edit `.env`:

```env
PHOWHISPER_API_URL=http://172.16.20.50:8765   # URL of PhoWhisper API server
PHOWHISPER_API_TOKEN=your-bearer-token-here   # Bearer token for API auth
PORT=7749                                      # Port for this proxy server
```

| Variable | Required | Default | Notes |
|---|---|---|---|
| `PHOWHISPER_API_URL` | No | `http://172.16.20.50:8765` | Change if upstream runs elsewhere |
| `PHOWHISPER_API_TOKEN` | Yes | — | Obtain from PhoWhisper API operator |
| `PORT` | No | `7749` | Change if port conflicts on your machine |

---

## Running

```bash
python server.py
```

Open **http://localhost:7749** in your browser.

The proxy binds to `0.0.0.0` — accessible from other machines on the same network at `http://<your-ip>:7749`.

---

## Verifying the Setup

1. Open http://localhost:7749
2. Status bar at top should show green dot with `PhoWhisper-large (cuda)`
3. If red dot: upstream API is unreachable — check `PHOWHISPER_API_URL` and network access
4. Click record button, speak, stop — transcription should appear within seconds

---

## Stopping the Server

`Ctrl+C` in the terminal running `server.py`.

---

## Running as a Background Service (optional)

Using `nohup`:
```bash
nohup python server.py > server.log 2>&1 &
echo $! > server.pid
```

Stop:
```bash
kill $(cat server.pid)
```

Using `systemd` (Linux):
```ini
# /etc/systemd/system/phowhisper-demo.service
[Unit]
Description=PhoWhisper STT Demo

[Service]
WorkingDirectory=/path/to/STT-PhoWhisper
ExecStart=/path/to/STT-PhoWhisper/.venv/bin/python server.py
EnvironmentFile=/path/to/STT-PhoWhisper/.env
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable phowhisper-demo
sudo systemctl start phowhisper-demo
```

---

## Changing the Port

If port 7749 conflicts, set `PORT` in `.env`:

```env
PORT=9876
```

Then restart `server.py`. Access at http://localhost:9876.

---

## Supported Audio Formats

File upload accepts: `wav`, `mp3`, `m4a`, `flac`, `ogg`, `webm`

Microphone recording captures: `audio/webm;codecs=opus` (browser-native)

Format compatibility depends on the upstream PhoWhisper API. All formats are forwarded as-is.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Red status dot on load | Upstream API unreachable | Check `PHOWHISPER_API_URL`, network, firewall |
| `Error: HTTP 401` | Wrong or missing token | Set correct `PHOWHISPER_API_TOKEN` in `.env` |
| `Error: HTTP 504` or timeout | Transcription taking >120s | Large file or overloaded GPU — retry or reduce audio length |
| Microphone access denied | Browser permission blocked | Allow microphone in browser settings |
| Port already in use | Another process on :7749 | Change `PORT` in `.env` |
| `ModuleNotFoundError` | Deps not installed or wrong venv | Run `pip install -r requirements.txt` in active venv |
| Blank page at `/` | `static/index.html` missing | Ensure `static/` directory exists with `index.html` |

---

## Notes

- The proxy does not implement authentication itself — restrict access at the network/firewall level if deploying beyond localhost
- No HTTPS by default — add a reverse proxy (nginx, caddy) if TLS is needed
- No rate limiting — upstream API may have its own limits
