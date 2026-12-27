"""What the Compare and Study pages show. No routes here."""
import math

from orchestrator.study import find_match, settings_for

from . import results

# Field, label, unit
ROWS = (("mode", "Decay mode", ""), ("events", "Events", ""), ("radius_cm", "Radius", "cm"),
        ("height_cm", "Height", "cm"), ("seed", "Seed", ""), ("esum_min_kev", "Tail above", "keV"))
DASHES = ("solid", "dash", "dot", "dashdot")
MAX_COMPARED = len(DASHES)


def containment(data):
    """Fraction of simulated decays that left all their energy, and its statistical error."""
    kept = float((data["edep_keV"] > data["sum_electron_keV"] - 1.0).mean())
    return kept, math.sqrt(kept * (1 - kept) / len(data["edep_keV"]))


def comparison(runs, fwhm, half_window, view, mode_names):
    resolution, width = results.settings(fwhm, half_window)
    rows = []
    for field, label, unit in ROWS:
        values = [getattr(run.settings, field) for run in runs]
        cells = [mode_names[v] if field == "mode" else f"{v:g} {unit}".strip() for v in values]
        if field == "esum_min_kev":
            cells = ["none" if not v else cell for v, cell in zip(values, cells)]
        rows.append({"label": label, "cells": cells, "differs": len(set(values)) > 1})

    curves, fractions, kept = [], [], []
    for number, run in enumerate(runs):
        data = results.events(run)
        fractions.append(results.percent_text(results.fraction(data, resolution, width)))
        kept.append("{:.1f} ± {:.1f}".format(*(100 * x for x in containment(data))))
        if view == "full" and run.settings.esum_min_kev:
            continue  # a tail run says nothing about lower energies
        bins = results.edges(view, fwhm)
        # Per decay, so runs of different sizes can be compared.
        curves.append({"name": f"Run {run.id} {run.name}".strip(), "mode": run.settings.mode,
                       "dash": DASHES[number], "edges": bins.tolist(),
                       "values": results.spectrum(data, resolution, bins).tolist()})
    low, high = results.window(resolution, width)
    return {"rows": rows, "fractions": fractions, "containment": kept,
            "plot": {"kind": "spectra", "curves": curves, "window": [float(low), float(high)]}}


def study(runs, build, base, parameter, values, metric, half_window):
    """One row per value. half_window None means ± FWHM/2 (or the default window)."""
    rows = []
    for value in values:
        run = find_match(runs, settings_for(base, parameter, value), build)
        row = {"value": value, "run": run, "text": "", "y": None, "error": None, "limit": False}
        if run and run.status == "done" and run.data_file.is_file():
            data = results.events(run)
            if metric == "containment":
                y, error = containment(data)
                row.update(y=100 * y, error=100 * error, text=f"{100 * y:.1f} ± {100 * error:.1f}")
            else:
                fwhm = value if parameter == "resolution" else results.DEFAULT_FWHM
                half = half_window if half_window is not None else fwhm / 2
                try:
                    resolution, width = results.settings(fwhm, half)
                    found = results.fraction(data, resolution, width)
                    row["text"] = results.percent_text(found)
                    if found["kind"] != "too_few":
                        row["y"] = 100 * found["value"]
                        row["limit"] = found["kind"] == "limit"
                        row["error"] = 100 * found.get("error", 0.0)
                except ValueError as error:
                    row["text"] = str(error)
        rows.append(row)
    return rows
