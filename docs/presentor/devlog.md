# Presenter devlog

Newest first. One entry per piece of work: what was done, why, and what is left.

## December 2026: phase 3, run and history

**Built:** FastAPI app with Runs, New run and Run detail, from the design handoff.

**Decisions**
- htmx polls for progress; no websockets and no Node build.
- "Add to queue" only queues. "Start run" or "Start queue" executes everything queued.
- The list shows "Created", not "Started": the store records no start time.
- The "In window" column is left out until phase 4 can fill it.
- Log view shows the last 12 lines, with a link to the full file.
- Plotly is not vendored yet; phase 4 adds it.

**Orchestrator changes**
- `claim()` and a single-statement delete, so a run cannot be deleted while it is starting.
- `recover()` and a `stopping` flag, for server start and shutdown.

**Found while checking in a browser**
- The log pushed everything else off the page.
- The name field and buttons were centred; the wrong tab was highlighted after an error.

**Checked:** automated tests, a click-through in headless Chromium, Ctrl+C during a run.
**Not checked:** other browsers, macOS, Windows, or use by a non-developer
(the phase's "done when").

## December 2026: phase 2, design

Direction "instrument datasheet", made by the project owner as static pages.
Rules and decisions are in [design.md](design.md).

## December 2026: phase 1, orchestrator

Settings, SQLite store, one-at-a-time runner and command line. See
[orchestrator.md](orchestrator.md). No isotope option, because the crystal is always germanium.
