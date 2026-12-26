#!/usr/bin/env bash
# Set up the build environment on Linux or macOS, then build and test.
# Usage: scripts/setup.sh [--yes]
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

YES=0
[ "${1:-}" = "--yes" ] && YES=1

confirm() {
    [ "$YES" = 1 ] && return 0
    local reply
    read -r -p "$1 [y/N] " reply
    [[ "$reply" =~ ^[Yy]$ ]]
}

case "$(uname -s)-$(uname -m)" in
    Linux-x86_64)  PLATFORM=linux-64 ;;
    Darwin-x86_64) PLATFORM=osx-64 ;;
    Darwin-arm64)  PLATFORM=osx-arm64 ;;
    *) die "unsupported platform: $(uname -s) $(uname -m)" ;;
esac

if ! find_conda; then
    confirm "No conda tool found. Download micromamba to $LOCAL_MAMBA?" || die "cancelled"
    command -v curl >/dev/null 2>&1 || die "curl is required"
    mkdir -p "$(dirname "$LOCAL_MAMBA")"
    curl -fsSL -o "$LOCAL_MAMBA" \
        "https://github.com/mamba-org/micromamba-releases/releases/latest/download/micromamba-$PLATFORM"
    chmod +x "$LOCAL_MAMBA"
    find_conda
fi
echo "Using $CONDA_BIN"

confirm "Install or update the '$ENV_NAME' environment? (several GB on first run)" || die "cancelled"
TOOL="$(basename "$CONDA_BIN")"
if env_exists; then
    if [ "$TOOL" = conda ]; then
        "$CONDA_BIN" env update -n "$ENV_NAME" -f "$ROOT/environment.yml"
    else
        "$CONDA_BIN" install -y -n "$ENV_NAME" -f "$ROOT/environment.yml"
    fi
else
    if [ "$TOOL" = conda ]; then
        "$CONDA_BIN" env create -f "$ROOT/environment.yml"
    else
        "$CONDA_BIN" create -y -f "$ROOT/environment.yml"
    fi
fi

"$ROOT/scripts/build.sh" --test
echo
echo "Setup complete. Try: scripts/run.sh run.mac"
