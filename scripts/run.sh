#!/usr/bin/env bash
# Run the simulator.
# Usage: scripts/run.sh              interactive window
#        scripts/run.sh run.mac      batch run
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

[ -x "$BUILD_DIR/BetaDecaySimulation" ] || die "not built yet. Run scripts/build.sh"

args=()
if [ $# -gt 0 ]; then
    # Accept a path from the current folder, or the name of a bundled macro.
    if [ -f "$1" ]; then
        args=("$(cd "$(dirname "$1")" && pwd)/$(basename "$1")")
    elif [ -f "$BUILD_DIR/$1" ]; then
        args=("$1")
    else
        die "macro not found: $1"
    fi
fi

cd "$BUILD_DIR"
in_env ./BetaDecaySimulation ${args[@]+"${args[@]}"}
