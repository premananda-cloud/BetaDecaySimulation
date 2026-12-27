#!/usr/bin/env bash
# Start the web interface. Usage: scripts/presentor.sh [--port 8000]
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ -x "$BUILD_DIR/BetaDecaySimulation" ] || die "not built yet. Run scripts/build.sh"
in_env env PYTHONPATH="$ROOT/presentor" python -m web "$@"
