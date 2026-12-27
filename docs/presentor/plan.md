# Presenter Plan

## Goal

A local web application to run, organise and examine simulations, usable by someone who does not write code.

## Stack

| Part | Choice |
|---|---|
| Orchestrator | Plain Python, no web code |
| Server | FastAPI, reachable only from this machine |
| Pages | Jinja templates and HTMX, no Node build step |
| Charts | Plotly, restyled to match our design |
| Run history | SQLite |
| Data and physics | `uproot` and the existing `analysis/` code |

All scripts, fonts and libraries are stored locally, so it works offline.

## Layout

```
presentor/
├── orchestrator/    # run settings, macros, processes, storage
├── web/             # routes, templates, static files
└── tests/
runs/                # one folder per run: settings, macro, log, ROOT file (ignored by Git)
```

## Design rules

The website is a working instrument, not a product landing page.

- No gradients, glows, glass effects or neon.
- No pill shapes. Corners are square or very slightly rounded.
- No grid of identical shadowed cards, hero section, emojis or decorative icons.
- No decorative animation. Motion only shows that something changed.
- Few colours, plain backgrounds. Colour carries meaning, such as which decay mode a curve is.
- Layout comes from alignment, spacing and thin rules.
- Dense, readable tables with units on every number.
- Plain labels in sentence case.

References to work from: journal figures, lab notebooks and instrument datasheets.

## Phases

### Phase 1: Orchestrator
- Describe a run as validated settings, and generate its macro from them.
- Start the simulator, capture the log, report progress, allow cancel.
- Queue one run at a time and save each in its own folder.
- A small command line for testing without the website.

**Done when:** a run made this way matches the same run made with `run.sh`.

### Phase 2: Design sessions
- List the screens: new run, run history, run detail, compare, study.
- Sketch the layout of each and agree what belongs on it.
- Try two or three visual directions as static pages, using real data from Phase 1.
- Fix colours, typeface, spacing, table and chart styles in one short design document.

**Done when:** you approve the static pages. No application pages are built before this.

### Phase 3: Run and history
- New run form, live progress, run history, run detail with settings and log.
- Delete and re-run.

**Done when:** someone who has not seen the project can run a simulation and find it again.

### Phase 4: Visualisation
- Energy spectra with adjustable resolution and window.
- Window fractions with their uncertainty and effective event count.
- Decay positions in the crystal, contained against escaped.
- Export plots and data.

**Done when:** the numbers match `scripts/analyze.sh` for the same file and settings.

### Phase 5: Compare and study
- Overlay several runs.
- Sweep one setting, such as crystal size, and plot the result.

**Done when:** the containment table in `physics.md` can be reproduced from the interface, within statistics.

### Phase 6: Ease of use
- One command to set up and start.
- Clear error messages, help text for physics terms, a short user guide.

**Done when:** a non-developer completes a run and a comparison using only the guide.

## Not in this plan

Particle tracks in the browser (the simulator does not save them), remote or multi-user access, and a desktop app.
