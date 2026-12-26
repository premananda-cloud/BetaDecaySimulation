# Beta Decay Simulation

A Geant4 simulation of double beta decay, currently being rebuilt.
See [the plan](docs/simulator/plan.md).

## Status

Phases 0 and 1 are in place:

- 2νββ and 0νββ decays are generated with [BxDecay0](https://github.com/BxCppDev/bxdecay0) (tested with Ge-76);
- generated electron energies are written to a ROOT file ([format](docs/simulator/output.md));
- there is no real detector yet, so no deposited energy is recorded.

## Quick start

```bash
scripts/setup.sh          # install dependencies, build, test
scripts/run.sh run.mac    # 2νββ batch run, output lands in build/
scripts/run.sh run_0nubb.mac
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
