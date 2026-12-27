"""A study varies one setting. Finished runs that match exactly are reused."""
from dataclasses import replace

PARAMETERS = {"size": "Radius, with height = 2 × radius (cm)",
              "radius": "Radius (cm)",
              "height": "Height (cm)",
              "resolution": "Resolution, FWHM (keV)"}
MAX_POINTS = 12


def parse_values(text):
    """Comma separated numbers, sorted and without repeats."""
    try:
        values = sorted({float(part) for part in text.split(",") if part.strip()})
    except ValueError:
        raise ValueError("Values must be numbers separated by commas.")
    if not 2 <= len(values) <= MAX_POINTS:
        raise ValueError(f"Give between 2 and {MAX_POINTS} different values.")
    return values


def settings_for(base, parameter, value):
    """The simulation needed for one point. Resolution is applied afterwards, so it needs no new one."""
    if parameter == "size":
        return replace(base, radius_cm=value, height_cm=2 * value)
    if parameter == "radius":
        return replace(base, radius_cm=value)
    if parameter == "height":
        return replace(base, height_cm=value)
    if parameter == "resolution":
        return base
    raise ValueError("Unknown setting to vary.")


def _key(settings):
    values = settings.to_dict()
    del values["threads"]  # results do not depend on the thread count
    return values


def find_match(runs, settings, build):
    """The newest run that gives, or will give, this result; else the newest failed attempt."""
    same = [r for r in reversed(runs) if _key(r.settings) == _key(settings)]
    for run in same:
        if run.status in ("queued", "running") or (run.status == "done" and run.build == build):
            return run
    return next((r for r in same if r.status in ("failed", "cancelled", "interrupted")
                 and r.build in ("", build)), None)


def queue_missing(store, base, parameter, values, build):
    """Queue every point that has no usable run. Returns how many were added."""
    points = [settings_for(base, parameter, value) for value in values]  # check all first
    added = 0
    for value, settings in zip(values, points):
        run = find_match(store.list(), settings, build)
        if run is None or run.status not in ("queued", "running", "done"):
            store.add(settings, "study" if parameter == "resolution" else f"study {parameter} {value:g}")
            added += 1
    return added
