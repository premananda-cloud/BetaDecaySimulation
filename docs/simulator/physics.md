# Physics model and limitations

## Model

| Item | Choice |
|---|---|
| Decay | BxDecay0, daughter ground state. `0nubb` is the light neutrino mass mechanism |
| Crystal | Cylinder, radius 4 cm, height 8 cm by default |
| Material | Germanium, 87 % Ge-76 and 13 % Ge-74 by atom fraction |
| Surroundings | Vacuum |
| Source | Uniform throughout the crystal |
| Physics | `G4EmStandardPhysics_option4`, `G4DecayPhysics`, 0.1 mm production cut |

## Containment of 0νββ in Ge-76

Fraction of 100,000 decays that deposit all of the generated energy (within 1 keV):

| Radius x height | Fully contained |
|---|---|
| 0.5 cm x 1 cm | 70.9 % |
| 1 cm x 2 cm | 81.1 % |
| 2 cm x 4 cm | 88.0 % |
| 4 cm x 8 cm | 92.7 % |

## Limitations

- **No dead layer.** Real germanium detectors have an inactive outer layer, so these fractions are optimistic.
- **No surroundings or backgrounds.** There is no cryostat, liquid argon or contamination.
- **Not validated against experimental data.** The tests check internal consistency only.
- The simulation does not compute nuclear matrix elements or half-lives.

See [analysis.md](analysis.md) for energy resolution, which is applied after the simulation.
