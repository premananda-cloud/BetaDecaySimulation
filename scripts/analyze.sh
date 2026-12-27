#!/usr/bin/env bash
# Analyse simulator output. Usage: scripts/analyze.sh build/bb_0nubb.root [more.root] [--fwhm 2.5]
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
in_env python "$ROOT/analysis/analyze.py" "$@"
