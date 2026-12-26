# Beta Decay Simulation

A Geant4 simulation of double beta decay, currently being rebuilt.
See [the plan](docs/simulator/plan.md).

## Status

Phase 0 (setup and refactor) is in place. The simulator builds and runs, but:

- it fires a single electron with a uniform energy up to the carbon-14 endpoint;
- it does not record energy deposits yet, so the output file reports no events;
- it does not simulate double beta decay yet.

## Quick start

```bash
scripts/setup.sh          # install dependencies, build, test
scripts/run.sh run.mac    # batch run, output lands in build/
scripts/run.sh            # interactive window (needs a display and OpenGL)
```

After editing code: `scripts/build.sh --test`.

| OS | How | Tested |
|---|---|---|
| Linux x86-64 | `scripts/setup.sh` | Yes |
| macOS | `scripts/setup.sh` | No |
| Windows | `.\scripts\setup.ps1` (uses WSL2) | No |

Dependencies are pinned in `environment.yml`.

## Layout

- `simulator/`: C++ source and macros
- `scripts/`: setup, build and run
- `docs/`: plan and change history
