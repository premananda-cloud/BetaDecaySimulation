#!/usr/bin/env bash
# Queue and manage simulation runs. Usage: scripts/bbrun.sh --help
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
in_env env PYTHONPATH="$ROOT/presentor" python -m orchestrator.cli "$@"
