# Shared by the other scripts. Source it, don't run it.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_NAME="betadecay"
BUILD_DIR="$ROOT/build"
LOCAL_MAMBA="$HOME/.local/bin/micromamba"

# A separately sourced geant4.sh must not leak into our environment.
unset LD_LIBRARY_PATH CMAKE_PREFIX_PATH Geant4_DIR

die() { echo "error: $*" >&2; exit 1; }

find_conda() {
    if command -v micromamba >/dev/null 2>&1; then CONDA_BIN="$(command -v micromamba)"
    elif [ -x "$LOCAL_MAMBA" ]; then CONDA_BIN="$LOCAL_MAMBA"
    elif command -v conda >/dev/null 2>&1; then CONDA_BIN="$(command -v conda)"
    else return 1
    fi
}

# Run a command inside the project environment.
in_env() {
    find_conda || die "no conda tool found. Run scripts/setup.sh first."
    case "$(basename "$CONDA_BIN")" in
        conda) "$CONDA_BIN" run --no-capture-output -n "$ENV_NAME" "$@" ;;
        *)     "$CONDA_BIN" run -n "$ENV_NAME" "$@" ;;
    esac
}

env_exists() { in_env true >/dev/null 2>&1; }
