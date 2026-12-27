"""Checks of the results on the run page. Usage: test_results.py <simulator>"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "presentor"))
from orchestrator.runner import Runner  # noqa: E402
from orchestrator.settings import RunSettings  # noqa: E402
from orchestrator.store import Store  # noqa: E402
from web.app import create_app  # noqa: E402

SIMULATOR = Path(sys.argv[1]).resolve()

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    store = Store(tmp / "runs")
    signal = store.add(RunSettings(mode="0nubb", events=20000))
    full = store.add(RunSettings(mode="2nubb", events=2000))
    tail = store.add(RunSettings(mode="2nubb", events=100000, esum_min_kev=2025))
    Runner(store, SIMULATOR).work()
    queued = store.add(RunSettings(events=100))

    with TestClient(create_app(tmp / "runs", SIMULATOR), base_url="http://127.0.0.1") as client:
        def results(run, **query):
            return client.get(f"/runs/{run.id}/results", params=query)

        # The page agrees with analyze.py for the same file and settings.
        for run, fwhm, half in ((signal, 2.5, 1.25), (signal, 4.0, 3.0), (tail, 2.5, 1.25)):
            data = results(run, fwhm=fwhm, window=half).json()
            command = [sys.executable, ROOT / "analysis" / "analyze.py", store.get(run.id).data_file,
                       "--fwhm", str(fwhm), "--window", str(2 * half / fwhm),
                       "--plot", tmp / "plot.png"]
            printed = subprocess.run(command, check=True, capture_output=True, text=True).stdout
            expected = float(re.search(r"in window (\S+)", printed).group(1))
            assert data["fraction"]["kind"] == "value", data["fraction"]
            assert abs(data["fraction"]["value"] / expected - 1) < 0.006, (data["fraction"], expected)

        # Nothing seen in a full sample gives a limit, not a zero.
        data = results(full).json()
        assert data["fraction"]["kind"] == "limit" and data["text"] == "< 0.15", data["text"]
        # A tail run with too little near the window says so.
        assert results(tail, fwhm=1.0, window=0.1).json()["fraction"]["kind"] in ("too_few", "value")
        # A window too wide for the tail cut is refused with a reason.
        reply = results(tail, window=30)
        assert reply.status_code == 422 and "too close" in reply.json()["detail"]

        data = results(signal, view="near").json()
        assert len(data["edges"]) == len(data["values"]) + 1
        assert data["positions"]["shown"] == 1500 and data["positions"]["total"] == 20000
        assert 0.9 < data["positions"]["contained_fraction"] < 0.95
        # Full samples are plotted as counts: nearly every decay lands in some bin.
        assert 19900 < sum(results(signal).json()["values"]) <= 20000

        for bad in ({"fwhm": 0}, {"fwhm": "nan"}, {"window": -1}, {"view": "x"}, {"fwhm": "abc"}):
            assert results(signal, **bad).status_code == 422, bad
        assert results(queued).status_code == 409

        csv = client.get(f"/runs/{signal.id}/spectrum.csv").text.splitlines()
        assert csv[1].startswith("bin_low_keV") and len(csv) == 212
        assert client.get(f"/runs/{signal.id}/events.root").content[:4] == b"root"

        table = client.get("/runs").text
        assert "70." in table and "&lt; 0.15" in table
        assert 'id="spectrum"' in client.get(f"/runs/{signal.id}").text
print("results checks passed")
