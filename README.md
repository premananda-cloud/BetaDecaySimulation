# Beta Decay Simulation

A Geant4 simulation of **double beta decay in a germanium detector**, with a local web
interface to run, organise and compare simulations.

It generates two-neutrino (2νββ) and neutrinoless (0νββ) decays with
[BxDecay0](https://github.com/BxCppDev/bxdecay0), tracks them through an enriched germanium
crystal and reports how much energy a detector would see.

![Spectra of the two decay modes compared](docs/images/compare.png)

## Quick start

```bash
git clone https://github.com/premananda-cloud/BetaDecaySimulation.git
cd BetaDecaySimulation
./start.sh
```

The first start installs the dependencies (several GB) and builds the simulator. Later
starts take seconds. The page opens at <http://127.0.0.1:8000>; Ctrl+C stops it.

| OS | How | Tested |
|---|---|---|
| Linux x86-64 | `./start.sh` | Yes |
| macOS | `./start.sh` | No |
| Windows | `.\scripts\setup.ps1` once, then `./start.sh` inside WSL2 | No |

## Using it

New here? Follow the [user guide](docs/presentor/user-guide.md). No coding is needed.

**Set up a run.** Choose the decay mode and crystal size. The drawing is to scale.

![New run form](docs/images/new-run.png)

**Find it again.** Every run is kept with its settings, log and data.

![List of runs](docs/images/runs.png)

**Read the result.** Spectrum, fraction of decays in the energy window, and where the
decays happened.

![Result of one run](docs/images/run.png)

**Vary one setting.** For example, how containment changes with crystal size.

![Containment against crystal size](docs/images/study-results.png)

## What is and is not modelled

The crystal is bare germanium in vacuum. There is no inactive outer layer, no
surroundings and no background radioactivity, and the results are not validated against
experimental data. Real detectors do worse than these numbers suggest. See
[physics and limitations](docs/simulator/physics.md).

## Command line

```bash
scripts/bbrun.sh run --mode 0nubb --events 20000 --name first   # managed runs
scripts/bbrun.sh list
scripts/run.sh run_0nubb.mac                                    # simulator directly
scripts/analyze.sh build/bb_0nubb.root                          # analyse its output
scripts/build.sh --test                                         # rebuild and test
```

## Layout

| Folder | Contents |
|---|---|
| `simulator/` | C++ Geant4 simulator |
| `analysis/` | Energy resolution and window |
| `presentor/` | Run management and web interface |
| `scripts/` | Setup, build, run |
| `docs/` | Documentation and history |

Dependencies are pinned in `environment.yml`.

## Documentation

- Simulator: [overview](docs/simulator/simulator.md), [architecture](docs/simulator/architecture.md),
  [output](docs/simulator/output.md), [analysis](docs/simulator/analysis.md)
- Presenter: [user guide](docs/presentor/user-guide.md), [web interface](docs/presentor/web.md),
  [orchestrator](docs/presentor/orchestrator.md), [design](docs/presentor/design.md),
  [devlog](docs/presentor/devlog.md)
- [Physics and mathematics outline](docs/physics_and_mathematics/outline.md)
