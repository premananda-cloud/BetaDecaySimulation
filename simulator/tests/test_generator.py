"""End-to-end checks of the decay generator. Usage: test_generator.py <simulator>"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import uproot

Q_KEV = 2039.0  # Ge-76
EVENTS = 20000
SIMULATOR = Path(sys.argv[1]).resolve()


def simulate(folder, mode, threads, seed=12345):
    name = f"{mode}_{threads}_{seed}"
    macro = folder / f"{name}.mac"
    macro.write_text(
        f"/run/numberOfThreads {threads}\n/run/initialize\n/bb/mode {mode}\n"
        f"/random/setSeeds {seed} 67890\n/analysis/setFileName {name}.root\n"
        f"/run/beamOn {EVENTS}\n"
    )
    subprocess.run([SIMULATOR, macro], cwd=folder, check=True, stdout=subprocess.DEVNULL)
    with uproot.open(folder / f"{name}.root") as file:
        data = file["events"].arrays(library="np")
    order = np.argsort(data["event_id"])
    return {key: values[order] for key, values in data.items()}


def check(data):
    assert np.array_equal(data["event_id"], np.arange(EVENTS)), "missing or duplicate events"
    assert np.all(data["n_electrons"] == 2)


with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    for mode in ("0nubb", "2nubb"):
        single = simulate(folder, mode, threads=1)
        multi = simulate(folder, mode, threads=4)
        check(single)
        check(multi)
        for column in ("sum_electron_keV", "e1_keV", "e2_keV"):
            assert np.array_equal(single[column], multi[column]), f"{mode}: thread dependence"

        total = single["sum_electron_keV"]
        print(f"{mode}: min {total.min():.1f}  mean {total.mean():.1f}  max {total.max():.1f} keV")
        if mode == "0nubb":
            assert np.all(np.abs(total - Q_KEV) < 1.0)
        else:
            assert total.max() <= Q_KEV + 1.0 and total.min() >= 0.0
            assert total.std() > 200.0, "spectrum is not continuous"
            assert 0.3 * Q_KEV < total.mean() < 0.7 * Q_KEV

    other = simulate(folder, "2nubb", threads=4, seed=999)
    assert not np.array_equal(other["sum_electron_keV"], multi["sum_electron_keV"]), "seed ignored"
print("generator checks passed")
