"""Checks of the orchestrator. Usage: test_orchestrator.py <simulator>"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import uproot

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from orchestrator.runner import Runner  # noqa: E402
from orchestrator.settings import RunSettings  # noqa: E402
from orchestrator.store import Store  # noqa: E402

SIMULATOR = Path(sys.argv[1]).resolve()


def energies(path):
    with uproot.open(path) as file:
        data = file["events"].arrays(library="np")
    return data["edep_keV"][np.argsort(data["event_id"])]


for bad in (dict(mode="x"), dict(events=0), dict(events="5\n/control/shell ls"),
            dict(radius_cm=-1), dict(mode="0nubb", esum_min_kev=2025)):
    try:
        RunSettings(**bad)
    except ValueError:
        continue
    raise AssertionError(f"accepted {bad}")

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    store = Store(tmp / "runs")
    runner = Runner(store, SIMULATOR)

    # Same result as running the simulator directly with a hand-written macro.
    run = store.add(RunSettings(mode="0nubb", events=2000), "check")
    updates = []
    assert runner.work(updates.append)
    run = store.get(run.id)
    assert run.status == "done" and run.progress == 2000, run
    (tmp / "direct.mac").write_text(
        "/run/initialize\n/bb/mode 0nubb\n/random/setSeeds 12345 67890\n"
        "/analysis/setFileName direct.root\n/run/beamOn 2000\n")
    subprocess.run([SIMULATOR, "direct.mac"], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
    assert np.array_equal(energies(run.data_file), energies(tmp / "direct.root"))

    # Cancel a queued run, and a running one.
    queued = store.add(RunSettings(events=100))
    store.request_cancel(queued.id)
    assert store.get(queued.id).status == "cancelled"
    long = store.add(RunSettings(events=2_000_000))
    runner.work(lambda r: r.status == "running" and store.request_cancel(r.id))
    assert store.get(long.id).status == "cancelled" and not long.data_file.exists()

    # A run cut off by a crash is not left as "running".
    stale = store.add(RunSettings(events=100))
    store.update(stale.id, status="running")
    runner.work()
    assert store.get(stale.id).status == "interrupted"

    # A failure is reported, not hidden.
    broken = store.add(RunSettings(events=100))
    (broken.folder / "run.mac").write_text("/no/such/command\n")
    runner.work()
    assert store.get(broken.id).status == "failed"

    store.delete(broken.id)
    assert not broken.folder.exists() and len(store.list()) == 4
print("orchestrator checks passed")
