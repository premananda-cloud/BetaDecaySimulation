"""Numbers and curves for one finished run. All physics comes from analysis/."""
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[2] / "analysis"))
from resolution import (Q_KEV, Resolution, fraction_in_window, load,  # noqa: E402
                        probability_in_window, spectrum, window)

DEFAULT_FWHM = 2.5
DEFAULT_HALF_WINDOW = 1.25
POSITIONS_SHOWN = 1500
COLUMNS = ["edep_keV", "sum_electron_keV", "x_mm", "y_mm", "z_mm",
           "esum_min_keV", "to_all_events"]


@lru_cache(maxsize=4)
def _load(path, modified):
    return load(path, COLUMNS)


def events(run):
    return _load(str(run.data_file), run.data_file.stat().st_mtime_ns)


def settings(fwhm, half_window):
    """Returns (resolution, window width in FWHM), or raises ValueError."""
    if not 0.1 <= fwhm <= 50:
        raise ValueError("FWHM must be between 0.1 and 50 keV.")
    if not 0.1 <= half_window <= 500:
        raise ValueError("The window must be between ± 0.1 and ± 500 keV.")
    resolution = Resolution(fwhm, a=min(1.0, fwhm**2))  # same default split as analyze.py
    return resolution, 2 * half_window / fwhm


def fraction(data, resolution, width):
    """What can honestly be said about the fraction of all decays in the window.

    kind is "value", "limit" (full sample, nothing there) or "too_few".
    """
    total = len(data["edep_keV"])
    if data["esum_min_keV"][0] == 0:
        expected = probability_in_window(data["edep_keV"], resolution, width).sum()
        if expected < 0.5:  # none seen: 95 % upper limit, rule of three
            return {"kind": "limit", "value": 3 / total, "events": total}
    value, error, effective = fraction_in_window(data, resolution, width)
    result = {"value": float(value), "error": float(error),
              "effective": float(effective), "events": total}
    return result | {"kind": "value" if effective >= 20 else "too_few"}


def percent_text(result):
    """Short form, for the run list and the run page."""
    if result["kind"] == "too_few":
        return "too few events"
    value = 100 * result["value"]
    text = f"{value:.1f}" if value >= 1 else f"{value:.2g}"
    if result["kind"] == "limit":
        return f"< {text}"
    error = 100 * result["error"]
    return f"{text} ± {error:.1f}" if value >= 1 else f"{text} ± {error:.1g}"


@lru_cache(maxsize=512)
def _default_cell(path, modified):
    data = load(path, ["edep_keV", "esum_min_keV", "to_all_events"])
    resolution, width = settings(DEFAULT_FWHM, DEFAULT_HALF_WINDOW)
    return percent_text(fraction(data, resolution, width))


def list_cell(run):
    """The "In window (%)" entry, at the default resolution and window."""
    if run.status != "done" or not run.data_file.is_file():
        return "–"
    try:
        return _default_cell(str(run.data_file), run.data_file.stat().st_mtime_ns)
    except (OSError, ValueError, KeyError):
        return "unreadable"


def edges(view, fwhm):
    if view == "full":
        return np.arange(0.0, 2100.0 + 10.0, 10.0)
    reach = max(30.0, 5 * fwhm)
    step = max(0.5, fwhm / 5)
    return np.arange(Q_KEV - reach, Q_KEV + reach + step, step)


def curve(data, resolution, view):
    """Histogram: counts for a full sample, fraction of all decays per keV for a tail."""
    bins = edges(view, resolution.fwhm_at_q)
    values = spectrum(data, resolution, bins)
    tail = bool(data["esum_min_keV"][0] > 0)
    if not tail:
        values = np.round(values * np.diff(bins) * len(data["edep_keV"]))
    return bins, values, "fraction of all decays per keV" if tail else "events per bin"


def positions(data):
    """A fixed subsample of decay points as radius and height in cm."""
    total = len(data["edep_keV"])
    contained = data["edep_keV"] > data["sum_electron_keV"] - 1.0
    pick = np.arange(total)
    if total > POSITIONS_SHOWN:
        pick = np.sort(np.random.default_rng(1).choice(total, POSITIONS_SHOWN, replace=False))
    r = np.hypot(data["x_mm"], data["y_mm"]) / 10
    z = data["z_mm"] / 10
    groups = {}
    for name, mask in (("contained", contained[pick]), ("escaped", ~contained[pick])):
        chosen = pick[mask]
        groups[name] = {"r": np.round(r[chosen], 3).tolist(), "z": np.round(z[chosen], 3).tolist()}
    return {"shown": len(pick), "total": total,
            "contained_fraction": float(contained.mean()), **groups}


def payload(run, fwhm, half_window, view):
    resolution, width = settings(fwhm, half_window)
    data = events(run)
    result = fraction(data, resolution, width)
    bins, values, unit = curve(data, resolution, view)
    low, high = window(resolution, width)
    return {"mode": run.settings.mode, "fraction": result, "text": percent_text(result),
            "edges": bins.tolist(), "values": values.tolist(), "unit": unit,
            "window": [float(low), float(high)], "positions": positions(data)}


def spectrum_csv(run, fwhm, half_window, view):
    resolution, _ = settings(fwhm, half_window)
    bins, values, unit = curve(events(run), resolution, view)
    lines = [f"# run {run.id}, {run.settings.mode}, {run.settings.events} events, "
             f"FWHM {fwhm} keV at {Q_KEV:g} keV, smearing seed 1",
             f"bin_low_keV,bin_high_keV,{unit.replace(' ', '_')}"]
    lines += [f"{a:g},{b:g},{v:.6g}" for a, b, v in zip(bins[:-1], bins[1:], values)]
    return "\n".join(lines) + "\n"
