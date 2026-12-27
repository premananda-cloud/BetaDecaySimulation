"""Checks of the web interface. Usage: test_web.py <simulator>"""
import sys
import tempfile
import time
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from web.app import create_app  # noqa: E402

SIMULATOR = Path(sys.argv[1]).resolve()
GOOD = {"name": "<b>x</b>", "mode": "0nubb", "radius": "2", "height": "4",
        "events": "2000", "seed": "1", "action": "start"}


def wait(client, run_id, wanted):
    for _ in range(300):
        text = client.get(f"/runs/{run_id}").text
        if f"{wanted}, created" in text:
            return text
        time.sleep(0.1)
    raise AssertionError(f"run {run_id} never became {wanted}")


with tempfile.TemporaryDirectory() as tmp:
    app = create_app(Path(tmp) / "runs", SIMULATOR)
    with TestClient(app, base_url="http://127.0.0.1") as client:
        assert "No runs yet" in client.get("/runs").text
        assert client.get("/static/app.css").status_code == 200

        # Bad values are explained and nothing is created.
        for bad in ({"radius": "-1"}, {"radius": "nan"}, {"events": "2.5"}, {"tail": "on"}):
            reply = client.post("/runs", data=GOOD | bad)
            assert reply.status_code == 422 and 'class="error"' in reply.text, bad
        assert "No runs yet" in client.get("/runs").text

        # Start, finish, list. Names are escaped.
        reply = client.post("/runs", data=GOOD)
        assert reply.url.path == "/runs/1"
        text = wait(client, 1, "Done")
        assert "<b>x</b>" not in text and "&lt;b&gt;x" in text
        assert client.get("/runs/1/log").status_code == 200
        assert "Done" in client.get("/runs/table").text

        # Queue only, then start the queue.
        client.post("/runs", data=GOOD | {"action": "queue"})
        assert "waiting in the queue" in client.get("/runs").text
        client.post("/queue/start")
        wait(client, 2, "Done")

        # Cancel a long run.
        client.post("/runs", data=GOOD | {"events": "5000000"})
        wait(client, 3, "Running")
        assert client.post("/delete", data={"id": "3"}).status_code == 409
        client.post("/runs/3/cancel")
        wait(client, 3, "Cancelled")

        # Other sites and unknown hosts are refused.
        evil = client.post("/delete", data={"id": "1"}, headers={"origin": "http://example.com"})
        assert evil.status_code == 403
        assert client.get("/runs", headers={"host": "example.com"}).status_code == 400

        assert "Delete 2 runs?" in client.get("/delete?id=1&id=2").text
        client.post("/delete", data={"id": ["1", "2"]})
        assert client.get("/runs/1").status_code == 404

        client.post("/runs", data=GOOD | {"events": "5000000"})
        wait(client, 4, "Running")
    # Leaving the block shuts the server down with a run in progress.
    with TestClient(create_app(Path(tmp) / "runs", SIMULATOR), base_url="http://127.0.0.1") as client:
        assert "Interrupted, created" in client.get("/runs/4").text
print("web checks passed")
