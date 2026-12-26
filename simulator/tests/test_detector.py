"""End-to-end checks of the detector response. Usage: test_detector.py <simulator>"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import uproot

EVENTS = 5000
SIMULATOR = Path(sys.argv[1]).resolve()


def simulate(folder, radius_cm, height_cm, threads=4):
    name = f"r{radius_cm}_h{height_cm}_t{threads}"
    macro = folder / f"{name}.mac"
    macro.write_text(
        f"/run/numberOfThreads {threads}\n"
        f"/bb/detector/radius {radius_cm} cm\n/bb/detector/height {height_cm} cm\n"
        f"/run/initialize\n/bb/mode 0nubb\n/random/setSeeds 12345 67890\n"
        f"/analysis/setFileName {name}.root\n/run/beamOn {EVENTS}\n"
    )
    subprocess.run([SIMULATOR, macro], cwd=folder, check=True, stdout=subprocess.DEVNULL)
    with uproot.open(folder / f"{name}.root") as file:
        data = file["events"].arrays(library="np")
    order = np.argsort(data["event_id"])
    return {key: values[order] for key, values in data.items()}


def contained(data):
    """Fraction of events depositing everything that was generated."""
    return np.mean(data["edep_keV"] > data["sum_electron_keV"] - 1.0)


def check(data, radius_cm, height_cm):
    assert np.array_equal(data["event_id"], np.arange(EVENTS)), "missing or duplicate events"
    assert np.all(data["edep_keV"] >= 0.0)
    assert np.all(data["edep_keV"] <= data["sum_electron_keV"] + 0.01), "energy created"

    radius, half = 10 * radius_cm, 5 * height_cm  # mm
    r2 = data["x_mm"] ** 2 + data["y_mm"] ** 2
    assert np.all(r2 <= radius**2 + 1e-6) and np.all(np.abs(data["z_mm"]) <= half + 1e-6)
    # Uniform in volume: half the decays lie within radius / sqrt(2).
    assert 0.47 < np.mean(r2 < radius**2 / 2) < 0.53


with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    results = []
    for radius, height in ((0.5, 1), (4, 8)):
        data = simulate(folder, radius, height)
        check(data, radius, height)
        results.append(contained(data))
        print(f"radius {radius} cm, height {height} cm: fully contained {results[-1]:.3f}")

    small, large = results
    assert large > small + 0.1, "containment should improve with crystal size"
    assert 0.8 < large < 1.0

    single = simulate(folder, 4, 8, threads=1)
    assert np.array_equal(single["edep_keV"], data["edep_keV"]), "thread dependence"
print("detector checks passed")
