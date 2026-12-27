"""Checks of help and failure messages. Usage: test_ease.py <simulator>"""
import re
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from orchestrator.runner import explain  # noqa: E402
from web.app import create_app  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    log = tmp / "log.txt"
    for text, code, expected in (("No space left on device", 1, "disk is full"),
                                 ("", -9, "memory"),
                                 ("Cannot set up Ge76", -6, "generator"),
                                 ("error while loading shared libraries", 127, "setup.sh"),
                                 ("???", 3, "code 3")):
        log.write_text(text)
        assert expected in explain(code, log), (text, explain(code, log))

    with TestClient(create_app(tmp / "runs", sys.argv[1]), base_url="http://127.0.0.1") as client:
        html = {"accept": "text/html"}
        help_page = client.get("/help").text
        # Every "What is this?" link points at a heading that exists.
        for page in ("/runs/new", "/study", "/compare"):
            for anchor in re.findall(r'href="/help#(\w+)"', client.get(page).text):
                assert f'id="{anchor}"' in help_page, (page, anchor)
        for path in ("/runs/99", "/nothing"):
            reply = client.get(path, headers=html)
            assert reply.status_code == 404 and "<h1>Not found</h1>" in reply.text, path
        client.post("/runs", data={"mode": "0nubb", "radius": "1", "height": "1",
                                   "events": "10", "seed": "1", "action": "queue"})
        assert "<h1>Not possible</h1>" in client.get("/runs/1/events.root", headers=html).text
        assert client.get("/runs/1/results").json()["detail"] == "This run has no result."
print("ease of use checks passed")
