# Design

Direction A, "instrument datasheet". Where this file and a page disagree, ask.

## Visual rules

| Item | Rule |
|---|---|
| Typeface | IBM Plex Sans 400 and 600. Log in the system monospace font |
| Sizes | Body 14 px, page title 22 px, section title 16 px, main result 36 px |
| Numbers | Tabular figures. Units in the column header or beside the value |
| Page padding | 24 px top and bottom, 32 px sides |
| Spacing | Steps of 4 px; usually 8, 12, 16, 24, 40 |
| Rules | 1 px `--ink` above major sections and under table headers, 1 px `--rule` between rows |
| Corners | 2 px |
| Controls | 44 px high for main actions and forms; compact filters may be 34 px |
| Buttons | Primary: `--ink` fill, white text. Secondary: white, `--control` border |
| Effects | No shadows, gradients, pills, icons or decorative motion |

Colour values are in `static/app.css`. Blue is 0νββ and orange is 2νββ. Always write the mode as text too. Two runs of the same mode differ by line style (solid, dashed).

## Charts (Plotly)

- White background, `--ink` axis lines, outside ticks, no toolbar (`displayModeBar: false`).
- Font IBM Plex Sans, 13 px. Axis titles include units.
- Line width 1.5 px, no fills. Markers 8 px on the study plot, with error bars.
- Energy window: a flat grey band behind the curves.
- Spectrum: counts on a log scale, energy in keV.
- Export plot and Export data are our own links, not the Plotly toolbar.

## Screens

### Runs
Columns: select, run, name, mode, events, radius, height, state, fraction in window, started. Newest first. Filter by name, mode and state. Compare needs two or more finished runs selected. Delete asks for confirmation.

### New run
Name, mode, radius, height, events. "Start run" queues and executes; "Add to queue" only queues. Only one run executes at a time, so "Start run" waits its turn if another is running. The crystal drawing, volume and uncertainty note update as values change. Take defaults and limits from `orchestrator/settings.py`.

### Run detail
Spectrum with resolution and window controls, fraction with uncertainty and effective event count, settings, decay positions (contained and escaped), log. "Re-run with changes" opens New run filled in.

### Compare
Overlaid spectra with a legend, then a table of settings and results. Shade cells that differ from the first run. Settings that match in all runs are listed in one line.

### Study
Choose the setting, range, step, events and mode. Show the number of runs on the button. Plot and table, each row linking to its run.

## States

The pipeline is `queued`, `running`, then `done`, `failed`, `cancelled` or `interrupted`. See `pages/states.html`. Label running progress as approximate. Only `done` runs show results.

## Mapping to the project

| Screen need | Source |
|---|---|
| Run list and states | `store.py` |
| Validation and macro | `settings.py` |
| Queue, progress, cancel | `runner.py` |
| Settings, log, data | `runs/<id>/settings.json`, `log.txt`, `events.root` |
| Spectra and fractions | `uproot` and `analysis/`, matching `scripts/analyze.sh` |

## Decisions

Agreed December 2026. Where these differ from the sections above, these apply.

| Question | Decision |
|---|---|
| Radius and height | cm |
| Isotope and Q value | Ge-76, 2039 keV |
| Default resolution and window | 2.5 keV FWHM, window Q ± 1.25 keV, as `analyze.sh` |
| No events in the window | Upper limit for a full run with zero events; otherwise below 20 effective events show "too few events" |
| Study reuses finished runs | Yes, if every setting, the seed and the simulator version match |
| Delete | Removes the run folder |
| New run, extra fields | Seed and endpoint tail under "Advanced" |
| Defaults | From `orchestrator/settings.py` |
| Decay positions | Radius against height; no 3D view |
