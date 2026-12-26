# Architecture

One event is one double beta decay.

```mermaid
flowchart LR
    M[Macro file] --> C[GeneratorConfig]
    M --> D[DetectorConstruction]
    C --> P[PrimaryGeneratorAction]
    B[(BxDecay0)] --> P
    D -->|decay position| P
    P -->|electrons| T[Geant4 tracking]
    T -->|energy deposits| S[CrystalSD]
    P --> E[EventAction]
    S --> E
    E --> F[(ROOT file)]
    R[RunAction] --> F
```

| Class | Responsibility |
|---|---|
| `main` | Starts Geant4, runs a macro or opens the window |
| `GeneratorConfig` | `/bb/isotope` and `/bb/mode` |
| `DetectorConstruction` | Crystal geometry, material, `/bb/detector/` commands |
| `PhysicsList` | Electromagnetic and decay physics |
| `ActionInitialization` | Creates the per-thread actions |
| `PrimaryGeneratorAction` | Turns a BxDecay0 decay into particles at a point in the crystal |
| `CrystalSD` | Sums deposited energy per event |
| `EventAction` | Fills one output row |
| `RunAction` | Books, opens and writes the file |

## Threads

Settings objects live on the master thread and are only read during a run. Each worker has
its own generator and sensitive detector. The generator draws from Geant4's per-event random
numbers, so a given seed yields the same event content at any thread count. Row order differs,
so sort by `event_id`.
