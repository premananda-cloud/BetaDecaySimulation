# Output format

A ROOT file (default `build/bb_events.root`) with one tree, `events`, and one row per decay.
Each run overwrites the file of the same name.

| Column | Meaning |
|---|---|
| `event_id` | Geant4 event number. Rows are not ordered when multithreaded |
| `isotope`, `mode` | What was generated |
| `n_electrons` | Number of primary electrons |
| `sum_electron_keV` | Summed kinetic energy of the primary electrons |
| `e1_keV`, `e2_keV` | Individual electron energies (0 if absent) |
| `edep_keV` | Energy deposited in the crystal |
| `x_mm`, `y_mm`, `z_mm` | Decay position, relative to the crystal centre |
| `esum_min_keV` | Lower limit on generated summed energy (0 = none) |
| `to_all_events` | Unrestricted decays per generated decay; divide counts by this |

`sum_electron_keV` is what was generated; `edep_keV` is what the crystal absorbed, with
perfect resolution (see [physics.md](physics.md)).

```python
import uproot
events = uproot.open("build/bb_events.root")["events"].arrays(library="np")
```

## Macro commands

| Command | Default |
|---|---|
| `/bb/detector/radius <value> <unit>` | 4 cm; before `/run/initialize` |
| `/bb/detector/height <value> <unit>` | 8 cm; before `/run/initialize` |
| `/bb/isotope <name>` | `Ge76` |
| `/bb/mode 2nubb\|0nubb` | `2nubb` |
| `/bb/esumMin <value> <unit>` | 0 (all decays); 2nubb only |
| `/analysis/setFileName <file>` | `bb_events.root` |
| `/random/setSeeds <a> <b>` | Geant4 default |
| `/run/numberOfThreads <n>` | Geant4 default; must come before `/run/initialize` |

`0nubb` is the light neutrino mass mechanism. Both modes decay to the daughter ground state.
