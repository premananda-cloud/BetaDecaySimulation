# Beta Decay Simulation

A Geant4 simulation of double beta decay in a germanium detector.

## Status

Phases 0 to 3 are complete:

- 2νββ and 0νββ decays generated with [BxDecay0](https://github.com/BxCppDev/bxdecay0);
- decays spread through an enriched germanium crystal that records deposited energy;
- one row per event in a ROOT file;
- energy resolution, a region of interest and spectra in Python.

Backgrounds and half-life sensitivity are not modelled.

Docs: [architecture](docs/simulator/architecture.md) ·
[physics and limitations](docs/simulator/physics.md) ·
[output and commands](docs/simulator/output.md) ·
[analysis](docs/simulator/analysis.md) ·
[plan](docs/simulator/plan.md)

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

## Managing runs

```bash
scripts/bbrun.sh run --mode 0nubb --events 20000 --name first
scripts/bbrun.sh list
```

Or use the web interface, then open the address it prints:

```bash
scripts/presentor.sh
```

See [the orchestrator](docs/presentor/orchestrator.md) and [the web interface](docs/presentor/web.md).

## Layout

- `simulator/`: C++ source and macros
- `presentor/`: run management and web interface
- `scripts/`: setup, build and run
- `docs/`: plan and change history
