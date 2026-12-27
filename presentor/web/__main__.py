"""Start the web interface. Run through ./start.sh or scripts/presentor.sh."""
import argparse
import socket
import sys
import threading
import webbrowser
from pathlib import Path

import uvicorn

from .app import ROOT, create_app

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--port", type=int, default=8000)
parser.add_argument("--runs", type=Path, default=ROOT / "runs")
parser.add_argument("--open", action="store_true", help="open the page in a browser")
args = parser.parse_args()
address = f"http://127.0.0.1:{args.port}"

with socket.socket() as probe:
    probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        probe.bind(("127.0.0.1", args.port))
    except OSError:
        sys.exit(f"Port {args.port} is in use. If the presenter is already running, open {address}.\n"
                 f"Otherwise choose another port: ./start.sh --port {args.port + 1}")

app = create_app(args.runs, ROOT / "build" / "BetaDecaySimulation")
print(f"Presenter: {address}  (Ctrl+C to stop)", flush=True)
if args.open:
    threading.Timer(1.5, webbrowser.open, [address]).start()
# This machine only. The interface has no accounts or passwords.
uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")
