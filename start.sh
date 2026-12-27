#!/usr/bin/env bash
# Set up what is missing, build, and open the web interface.
# Usage: ./start.sh [--port 8000] [--no-browser]
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/scripts/common.sh"

# A failed import also means setup is needed, for example after new packages were added.
if ! find_conda || ! in_env python -c "import fastapi, uvicorn, jinja2, multipart, uproot" >/dev/null 2>&1; then
    echo "First-time setup. This downloads several GB and takes a while."
    "$ROOT/scripts/setup.sh"
fi

echo "Checking the simulator is up to date..."
log="$(mktemp)"
if ! "$ROOT/scripts/build.sh" >"$log" 2>&1; then
    tail -n 30 "$log" >&2
    die "the simulator did not build. Full output: $log. Try: scripts/build.sh --clean"
fi
rm -f "$log"

browser=(--open)
args=()
for arg in "$@"; do
    if [ "$arg" = "--no-browser" ]; then browser=(); else args+=("$arg"); fi
done
exec "$ROOT/scripts/presentor.sh" ${browser[@]+"${browser[@]}"} ${args[@]+"${args[@]}"}
