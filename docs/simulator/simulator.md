# Simulator

A tracking document: what exists, what it can do, and what is missing.
Details live in [architecture.md](architecture.md), [physics.md](physics.md) and [output.md](output.md).

**State:** Phases 0–2 integrated. Phase 3 is written as a patch but not applied.

## Features

- [x] 2νββ and 0νββ generation with BxDecay0, ground state of the daughter
- [x] Cylindrical germanium crystal (87 % Ge-76), which is also the source
- [x] Configurable crystal radius and height
- [x] Deposited energy and decay position per event
- [x] ROOT output, multithreaded
- [x] Same seed gives the same results at any thread count (sort by `event_id`)
- [x] Setup, build and run scripts
- [x] Generator and detector tests

## Parts

| Part | Job |
|---|---|
| `GeneratorConfig` | Isotope and decay mode from macros |
| `PrimaryGeneratorAction` | Makes one decay at a random point in the crystal |
| `DetectorConstruction` | Crystal shape and material |
| `PhysicsList` | How particles interact |
| `CrystalSD` | Adds up deposited energy |
| `EventAction` | Writes one row per event |
| `RunAction` | Opens and saves the output file |
| `ActionInitialization` | Creates the per-thread objects |
| `scripts/` | Setup, build, run |
| `simulator/tests/` | End-to-end checks |

## What I can do with it

| Task | How |
|---|---|
| Generate 2νββ | `scripts/run.sh run.mac` |
| Generate 0νββ | `scripts/run.sh run_0nubb.mac` |
| Study containment against crystal size | Set `/bb/detector/radius` and `height` before `/run/initialize` |
| Repeat a run exactly | Same `/random/setSeeds` |
| Look at geometry and tracks | `scripts/run.sh` (interactive, not yet tested) |

## Things to watch

- `/bb/isotope` changes only the decay. The crystal stays germanium, so another isotope is not a physical detector model.
- Each run overwrites an output file of the same name.
- The output does not record crystal size or seed. Keep the macro with the result.
- Containment figures are optimistic: no dead layer.

## To add

In suggested order.

- [ ] Energy resolution and region of interest (Phase 3)
- [ ] Store run settings (size, seed, versions) in the output file
- [ ] Dead layer on the crystal
- [ ] Surroundings: cryostat or liquid argon
- [ ] Backgrounds: Bi-214 and Tl-208
- [ ] Half-life sensitivity estimate

## Possibly missing

- [ ] Validation against published efficiencies or data
- [ ] A licence file (BxDecay0 is GPL-3)
- [ ] Automated tests on every push (CI)
- [ ] Testing on macOS and Windows
- [ ] Multi-site event discrimination, which real experiments use to reject background
- [ ] Decays to excited states of the daughter
