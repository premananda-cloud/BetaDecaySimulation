"""Checks of Compare and Study. Usage: test_study.py <simulator>"""
import re
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from orchestrator.settings import RunSettings  # noqa: E402
from orchestrator.store import Store  # noqa: E402
from web.app import create_app  # noqa: E402

SIMULATOR = Path(sys.argv[1]).resolve()
# docs/simulator/physics.md, 100 000 decays each
CONTAINMENT = {0.5: 70.9, 1: 81.1, 2: 88.0, 4: 92.7}
STUDY = {"parameter": "size", "values": "0.5, 1, 2, 4", "metric": "containment",
         "mode": "0nubb", "events": "20000", "seed": "12345"}


def csv(client, query):
    lines = client.get("/study.csv", params=query).text.splitlines()[2:]
    return [line.split(",") for line in lines]


def finish(client, query):
    for _ in range(600):
        rows = csv(client, query)
        if all(row[1] for row in rows):
            return rows
        time.sleep(0.1)
    raise AssertionError(f"study did not finish: {rows}")


with tempfile.TemporaryDirectory() as tmp:
    runs = Path(tmp) / "runs"
    # A database from before the build column must still open.
    runs.mkdir()
    with sqlite3.connect(runs / "runs.db") as db:
        db.execute("CREATE TABLE runs (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,"
                   "status TEXT NOT NULL, settings TEXT NOT NULL, progress INTEGER NOT NULL DEFAULT 0,"
                   "cancel INTEGER NOT NULL DEFAULT 0, created TEXT NOT NULL,"
                   "message TEXT NOT NULL DEFAULT '')")
    db.close()
    store = Store(runs)
    assert store.add(RunSettings(events=100)).build == ""
    store.delete(1)

    with TestClient(create_app(runs, SIMULATOR), base_url="http://127.0.0.1") as client:
        # The containment table is reproduced within statistics.
        client.post("/study", data=STUDY)
        for row in finish(client, STUDY):
            value, percent, error = float(row[0]), float(row[1]), float(row[2])
            print(f"radius {value} cm: {percent:.2f} ± {error:.2f}, documented {CONTAINMENT[value]}")
            assert abs(percent - CONTAINMENT[value]) < 4 * error + 0.1
        assert len(store.list()) == 4

        # Repeating it, or asking a different question of the same runs, adds nothing.
        client.post("/study", data=STUDY)
        client.post("/study", data=STUDY | {"metric": "window"})
        sharp = {"parameter": "resolution", "values": "1.5, 2.5, 5", "metric": "window",
                 "mode": "0nubb", "events": "20000", "seed": "12345", "radius": "4", "height": "8",
                 "window": "1.25"}
        client.post("/study", data=sharp)
        assert len(store.list()) == 4, "finished runs were not reused"
        values = [float(row[1]) for row in finish(client, sharp)]
        assert values == sorted(values, reverse=True), "worse resolution must lose signal"

        # A run from another simulator build is not reused.
        store.update(store.list()[0].id, build="old")
        client.post("/study", data=STUDY)
        assert len(store.list()) == 5
        finish(client, STUDY)
        assert 'id="chart-data"' in client.get("/study", params=STUDY).text

        for bad in ({"values": "1"}, {"values": "a,b"}, {"values": "1, 999"},
                    {"parameter": "resolution"}, {"events": "0"}, {"window": "x"}):
            assert client.post("/study", data=STUDY | bad).status_code == 422, bad
        assert len(store.list()) == 5

        text = client.get("/compare?id=2&id=5").text
        assert "Radius (differs)" in text and "Events (differs)" not in text
        assert re.search(r'"kind": ?"spectra"', text)
        assert "Tick 2 to 4" in client.get("/compare?id=2").text
        assert client.get("/compare?id=2&id=99").status_code == 404
        assert client.get("/compare?id=2&id=5&fwhm=0").status_code == 422
        assert "Compare selected" in client.get("/runs").text
print("study checks passed")
