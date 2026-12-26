# Simulator Plan

## Goal

A clean, reproducible Geant4 simulation of double beta decay (2νββ and 0νββ) in a detector. Linux comes first.

## Scope

**In:** environment setup, repository refactor, decay generation, detector response (Phases 0–2).

**Later:** energy resolution and analysis, backgrounds, sensitivity, presenter (Python), launcher app (Rust).

**Working assumption:** Ge-76 in a high-purity germanium detector. Confirm before Phase 1.

## Target layout

```
BetaDecaySimulation/
├── README.md
├── .gitignore
├── environment.yml          # pinned dependencies
├── scripts/
│   ├── setup.sh             # Linux and macOS
│   ├── setup.ps1            # Windows: prepares WSL2, then runs setup.sh
│   ├── build.sh
│   └── run.sh
├── simulator/
│   ├── CMakeLists.txt
│   ├── include/
│   ├── src/
│   ├── macros/              # run.mac, vis.mac, init_vis.mac
│   └── tests/
├── presenter/               # placeholder for now
├── docs/
│   ├── BetaDecaySimulation/ # Architecture, TechStack
│   ├── simulator/           # this plan, physics notes, output format
│   └── presenter/
└── devlog/
```

## Environment setup

| OS | Approach | Support |
|---|---|---|
| Linux (x86-64) | conda-forge packages for Geant4 and BxDecay0 | Primary, tested |
| macOS (Intel, Apple Silicon) | Same script | Best effort |
| Windows | WSL2, then the Linux steps | Best effort |

- The conda-forge packages avoid compiling Geant4 from source. Native Windows is skipped because these packages aren't built for it.
- `setup.sh` should: check the OS, find or install a conda-compatible tool, create the environment from `environment.yml`, and verify it with a test build.
- It must be safe to run twice, use no hardcoded home paths, and ask before installing anything.
- Pin Geant4, BxDecay0 and CMake versions once a combination is proven to work.

## Phase 0: Setup and refactor

1. Commit the file moves on their own, before any code edits, so Git history stays readable.
2. Add `.gitignore` (`build/`, outputs, editor files) and untrack committed build files.
3. Remove `files/`, `sumarry/`, `FINAL_MISSING_FILES.md` and duplicate docs. The `vBUp` tag keeps them.
4. Delete the unused `BetaDecayConsole.h` if nothing needs it (check for `BetaDecay.h` leftovers too).
5. Write the setup and build scripts.
6. Fix CMake: list sources explicitly, set the C++ standard, copy macros into the build folder.
7. Make batch mode run without a display.
8. Write one short, accurate README.

**Done when:** a fresh clone on Linux goes from setup to a finished batch run using only the documented commands.

## Phase 1: Decay generator

1. Test BxDecay0 with multithreading first. Fall back to single-threaded if it crashes.
2. Replace the hand-written generator with a thin wrapper around BxDecay0.
3. Make isotope, decay mode, event count and random seed configurable from macros.
4. Remove unused structs, enums and stub methods.
5. Record the generated electron energies.

**Done when:**
- 0νββ electron energies sum to about 2039 keV.
- 2νββ gives a continuous summed spectrum ending at that value.
- The same seed and thread setup reproduces the same results.

## Phase 2: Detector

1. Build a cylindrical germanium crystal enriched in Ge-76, with decays spread uniformly inside it.
2. Add a sensitive detector that sums the deposited energy per event.
3. Write output with `G4AnalysisManager` in ROOT format, merging threads safely. Python can later read it with `uproot`.
4. Document the output columns: event ID, decay mode, generated energy, deposited energy.
5. Make crystal dimensions configurable.

**Done when:**
- Every simulated event has an output row.
- Deposited energy does not exceed the available decay energy.
- The fraction of 0νββ events fully contained is measured and changes sensibly with crystal size.
- An automated test runs a small batch and checks the above.

## Conventions

- One class per header and source pair, with consistent `.hh` and `.cc` naming.
- A branch or small set of commits per phase, with a devlog entry and a tag at the end.
- No claim in the docs without a run or test that shows it.

## Risks

| Risk | Response |
|---|---|
| BxDecay0 and Geant4 versions don't match | Settle versions at the start of Phase 0 |
| Multithreading crash | Run single-threaded until fixed |
| macOS or Windows drift | Label them untested until someone runs them |

## Open decisions

- Isotope and detector: is Ge-76 right for the research?
- Keep interactive visualization in the simulator, or batch only?
- License: check BxDecay0's terms before choosing one.
