# Presenter devlog

Newest first. One entry per piece of work: what was done, why, and what is left.

## December 2026: phase 6, ease of use

**Built:** `start.sh`, Help page with links from the screens, plain failure messages,
pages instead of raw errors, user guide, README with screenshots.

**Checked:** `start.sh` on an existing installation, the busy-port message, help links.
**Not checked:** a first-time install through `start.sh`, and the phase's "done when":
a non-developer completing a run and a comparison with only the guide.

## December 2026: phase 5, compare and study

**Built:** Compare (overlay and settings table) and Study (vary one setting).

**Decisions**
- Each run records a build hash. Old databases gain the column automatically.
- A study is described by its web address, so it can be bookmarked; it is not stored.
- Compare scales curves per decay. Line style separates runs, colour keeps meaning mode.
- A resolution study uses one simulation and needs the window fraction.

**Checked:** the containment table in `physics.md` is reproduced within statistics;
runs are reused; browser click-through.
**Not checked:** other browsers; studies with several million events per point.

## December 2026: phase 4, visualisation

**Built:** spectrum with adjustable resolution and window, window fraction, decay
positions, PNG/SVG/CSV/ROOT export, "In window" column.

**Decisions**
- All physics stays in `analysis/`. The plotting histogram moved into `resolution.py`
  so `analyze.py` and the page share it.
- Full runs plot counts; tail runs plot the fraction of all decays per keV.
- A full run with nothing in the window shows an upper limit, not zero.
- At most 1500 decay positions are drawn.

**Found while checking in a browser:** wide inputs; negative radii on the position plot.

**Checked:** page values agree with `analyze.py`; click-through and exports in headless Chromium.
**Not checked:** other browsers. Runs of several million events will be slow to open.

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
