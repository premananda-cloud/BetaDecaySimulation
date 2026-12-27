# Web interface

```bash
scripts/presentor.sh              # http://127.0.0.1:8000
scripts/presentor.sh --port 8500
```

Ctrl+C stops the server. A run in progress is stopped and marked `interrupted`.

## Screens

| Screen | State |
|---|---|
| Runs: filter, delete, start a waiting queue | Done |
| New run | Done |
| Run detail: progress, cancel, settings, log, re-run | Done |
| Spectrum, window fraction, decay positions | Phase 4 |
| Compare, Study | Phase 5 |

## Parts

| File in `presentor/web/` | Job |
|---|---|
| `app.py` | Routes |
| `forms.py` | Checks the New run form |
| `worker.py` | Runs the queue in a background thread |
| `templates/` | Jinja pages; names starting `_` are htmx fragments |
| `static/` | Stylesheet, crystal drawing, fonts, htmx (all local) |

The web code calls the orchestrator and holds no simulation logic.

## Safety

There are no accounts, so the server listens on 127.0.0.1 only, rejects other host
names, and refuses form posts that come from another website.
