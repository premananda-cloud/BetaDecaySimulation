#!/usr/bin/env bash
# Configure and build the simulator.
# Usage: scripts/build.sh [--clean] [--test]
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

CLEAN=0
TEST=0
for arg in "$@"; do
    case "$arg" in
        --clean) CLEAN=1 ;;
        --test)  TEST=1 ;;
        *) die "unknown option: $arg" ;;
    esac
done

[ "$CLEAN" = 1 ] && rm -rf "$BUILD_DIR"

# $CONDA_PREFIX is expanded inside the environment, not here.
in_env bash -c 'cmake -S "$1" -B "$2" -G Ninja -DCMAKE_PREFIX_PATH="$CONDA_PREFIX"' \
    _ "$ROOT/simulator" "$BUILD_DIR"
in_env cmake --build "$BUILD_DIR"

if [ "$TEST" = 1 ]; then
    in_env ctest --test-dir "$BUILD_DIR" --output-on-failure
fi
