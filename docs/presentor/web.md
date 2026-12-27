# Web interface

```bash
./start.sh                        # set up if needed, build, open the browser
scripts/presentor.sh              # server only, http://127.0.0.1:8000
scripts/presentor.sh --port 8500
```

Ctrl+C stops the server. A run in progress is stopped and marked `interrupted`.

## Screens

| Screen | State |
|---|---|
| Runs: filter, delete, start a waiting queue | Done |
| New run | Done |
| Run detail: progress, cancel, settings, log, re-run | Done |
| Run detail: spectrum, window fraction, decay positions, exports | Done |
| Compare: 2 to 4 finished runs | Done |
| Study: vary size, radius, height or resolution | Done |
| Help | Done |

## Parts

| File in `presentor/web/` | Job |
|---|---|
| `app.py` | Routes |
| `forms.py` | Checks the New run form |
| `results.py` | Numbers and curves, using `analysis/` |
| `charts.py` | What Compare and Study show |
| `worker.py` | Runs the queue in a background thread |
| `templates/` | Jinja pages; names starting `_` are htmx fragments |
| `static/` | Stylesheet, crystal drawing, fonts, htmx, Plotly (all local) |

The web code calls the orchestrator and holds no simulation logic.

## Reading the window fraction

| Shown | Meaning |
|---|---|
| `70.4 ± 0.1` | Value and statistical error, backed by at least 20 effective events |
| `< 0.015` | Full run, nothing reached the window: 95 % upper limit (3 / events) |
| too few events | Not enough near the window to quote a number; use a tail run |

It is a percentage of all decays of that mode. `analyze.sh` prints a plain fraction,
so its number is 100 times smaller. The error is statistical only.

## Reusing runs

A study reuses a run when mode, events, crystal size, seed and tail setting all match, and
it was made by the same simulator. That is recorded as a hash of the program and
`environment.yml`. Thread count is ignored, as it does not change results. Runs made
before phase 5 have no hash and are not reused.

## Safety

There are no accounts, so the server listens on 127.0.0.1 only, rejects other host
names, and refuses form posts that come from another website.
