# Physics and Mathematics: Document Outline

A plan for a LaTeX document. It lists what each chapter must cover. No theory is written here.

## Rules for writing it

- Define every symbol once, and give units.
- Cite a source for every formula and measured value.
- Mark each statement as established theory, an assumption of this project, or a simulation result.
- End each chapter with "Where this appears in the code".

## Chapters

| # | Chapter | Must cover | Code |
|---|---|---|---|
| 1 | Introduction | The question studied, scope, notation | — |
| 2 | Beta decay | Single beta decay, conservation laws, the neutrino, Q-value, Fermi theory, Coulomb correction | Background only |
| 3 | Double beta decay | Why some nuclei allow it, 2νββ and 0νββ, what observing 0νββ would imply, decay rate, phase space, nuclear matrix elements | `GeneratorConfig` |
| 4 | Electron energy spectra | Summed and single-electron distributions for both modes, endpoint behaviour | BxDecay0 |
| 5 | Monte Carlo method | Random sampling, seeds and reproducibility, statistical error, weighting of restricted samples | `PrimaryGeneratorAction` |
| 6 | Interaction with matter | Electron energy loss, bremsstrahlung, photon interactions, particle range in germanium, production cuts | `PhysicsList` |
| 7 | Germanium detectors | Working principle, enrichment, dead layer, containment efficiency | `DetectorConstruction`, `CrystalSD` |
| 8 | Sampling the geometry | Deriving a uniform random point in a cylinder | `SamplePoint()` |
| 9 | Energy resolution | Sources of spread, FWHM and sigma, energy dependence, region of interest | Phase 3 |
| 10 | Backgrounds and sensitivity | Natural radioactivity, background index, half-life from counts, limit setting | Future |
| 11 | Limitations | What the model leaves out and how that affects results | [physics.md](../simulator/physics.md) |

## Suggested order

Write chapters 3, 4, 7 and 8 first: they explain what the current code does. Add 9 when Phase 3 is in, and 10 last.

## Sources to start from

- Geant4 Physics Reference Manual
- The BxDecay0 repository and the Decay0 papers it cites
- Particle Data Group review on neutrinoless double beta decay
- G. F. Knoll, *Radiation Detection and Measurement*
- GERDA, Majorana and LEGEND publications

## Suggested LaTeX layout

```
docs/physics_and_mathematics/
├── outline.md
├── main.tex
├── chapters/
├── figures/
└── references.bib
```
