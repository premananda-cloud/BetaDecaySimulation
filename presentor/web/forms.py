"""Turns the New run form into checked settings."""
from orchestrator.settings import RunSettings

TAIL_ESUM_MIN_KEV = 2025.0  # as in simulator/macros/run_tail.mac
NAME_LENGTH = 80

FIELDS = {  # form field: (setting, type, label)
    "radius": ("radius_cm", float, "Radius (cm)"),
    "height": ("height_cm", float, "Height (cm)"),
    "events": ("events", int, "Events"),
    "seed": ("seed", int, "Seed"),
}


def defaults():
    s = RunSettings()
    return {"name": "", "mode": "0nubb", "radius": f"{s.radius_cm:g}", "height": f"{s.height_cm:g}",
            "events": str(s.events), "seed": str(s.seed), "tail": ""}


def from_run(run):
    s = run.settings
    return {"name": run.name, "mode": s.mode, "radius": f"{s.radius_cm:g}",
            "height": f"{s.height_cm:g}", "events": str(s.events), "seed": str(s.seed),
            "tail": "on" if s.esum_min_kev else ""}


def parse(values):
    """Returns (settings or None, {field: message})."""
    chosen, errors = {"mode": values["mode"]}, {}
    for field, (setting, kind, label) in FIELDS.items():
        try:
            chosen[setting] = kind(values[field].strip())
            RunSettings(**{setting: chosen[setting]})  # range check, one field at a time
        except ValueError as error:
            text = str(error)
            if text.startswith(setting):
                errors[field] = label + text[len(setting):].split(", got")[0] + "."
            else:
                errors[field] = f"{label} must be a {'whole ' if kind is int else ''}number."
    if values["tail"]:
        if values["mode"] == "2nubb":
            chosen["esum_min_kev"] = TAIL_ESUM_MIN_KEV
        else:
            errors["tail"] = "The tail run applies to 2νββ only."
    if len(values["name"]) > NAME_LENGTH:
        errors["name"] = f"Name can be at most {NAME_LENGTH} characters."
    if errors:
        return None, errors
    try:
        return RunSettings(**chosen), {}
    except ValueError as error:
        return None, {"mode": str(error)}
