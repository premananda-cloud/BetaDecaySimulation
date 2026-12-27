"""Checks of resolution, window and tail weighting. Usage: test_analysis.py <simulator>"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from resolution import (FWHM_PER_SIGMA, Q_KEV, Resolution, fraction_in_window, load,
                        probability_in_window)

SIMULATOR = Path(sys.argv[1]).resolve()


def simulate(folder, name, mode, events, esum_min=0):
    macro = folder / f"{name}.mac"
    macro.write_text(
        f"/run/initialize\n/bb/mode {mode}\n/bb/esumMin {esum_min} keV\n"
        f"/random/setSeeds 12345 67890\n/analysis/setFileName {name}.root\n/run/beamOn {events}\n"
    )
    subprocess.run([SIMULATOR, macro], cwd=folder, check=True, stdout=subprocess.DEVNULL)
    return load(folder / f"{name}.root")


resolution = Resolution(2.5)
assert np.isclose(resolution.sigma(Q_KEV) * FWHM_PER_SIGMA, 2.5)
smeared = resolution.smear(np.full(200000, Q_KEV), seed=3)
assert abs(smeared.std() * FWHM_PER_SIGMA - 2.5) < 0.03
assert np.array_equal(smeared, resolution.smear(np.full(200000, Q_KEV), seed=3))
assert resolution.smear([0.0])[0] == 0.0
# A window one FWHM wide holds 76.1 % of a Gaussian centred on it.
assert np.isclose(probability_in_window([Q_KEV], resolution)[0], 0.761, atol=0.001)

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    signal = simulate(folder, "signal", "0nubb", 20000)
    efficiency, _, _ = fraction_in_window(signal, resolution)
    print(f"0nubb efficiency {efficiency:.3f}")
    assert 0.69 < efficiency < 0.73

    # Restricted and weighted must agree with unrestricted where both have events.
    full = simulate(folder, "full", "2nubb", 200000)
    tail = simulate(folder, "tail", "2nubb", 20000, esum_min=1400)
    assert np.all(tail["sum_electron_keV"] >= 1399)
    in_full = np.mean(full["sum_electron_keV"] > 1500)
    in_tail = np.sum(tail["sum_electron_keV"] > 1500) / len(tail["event_id"]) / tail["to_all_events"][0]
    print(f"2nubb above 1500 keV: full {in_full:.5f}, weighted tail {in_tail:.5f}")
    assert abs(in_tail / in_full - 1) < 0.08


    # The leakage estimate must rest on enough events and not depend on the cut.
    low_cut = simulate(folder, "cut2025", "2nubb", 200000, esum_min=2025)
    high_cut = simulate(folder, "cut2029", "2nubb", 200000, esum_min=2029)
    first, first_error, first_n = fraction_in_window(low_cut, resolution)
    second, second_error, second_n = fraction_in_window(high_cut, resolution)
    print(f"leakage {first:.3g} ({first_n:.0f} events), {second:.3g} ({second_n:.0f} events)")
    assert first_n > 20 and second_n > 20
    assert abs(first - second) < 5 * np.hypot(first_error, second_error)
print("analysis checks passed")
