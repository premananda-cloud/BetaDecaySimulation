"""Start the web interface. Run through scripts/presentor.sh."""
import argparse
from pathlib import Path

import uvicorn

from .app import ROOT, create_app

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--port", type=int, default=8000)
parser.add_argument("--runs", type=Path, default=ROOT / "runs")
args = parser.parse_args()

app = create_app(args.runs, ROOT / "build" / "BetaDecaySimulation")
print(f"Presenter: http://127.0.0.1:{args.port}  (Ctrl+C to stop)")
# This machine only. The interface has no accounts or passwords.
uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")
