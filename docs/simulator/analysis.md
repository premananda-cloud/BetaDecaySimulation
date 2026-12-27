# Analysis: resolution and region of interest

```bash
scripts/run.sh run.mac          # full 2nubb spectrum
scripts/run.sh run_0nubb.mac    # signal
scripts/run.sh run_tail.mac     # 2nubb endpoint, about 1-2 minutes
scripts/analyze.sh build/bb_events.root build/bb_0nubb.root build/bb_tail.root
```

This prints the fraction of decays in the window and writes `spectra.png`.

## Model

- `FWHM(E) = sqrt(a + b*E)`, Gaussian. `b` is fixed by the FWHM at 2039 keV.
- Defaults: `--fwhm 2.5` (keV at Q), `--a 1.0` (keV²), `--window 1.0` (in FWHM, centred on Q).
- The default `a` is an assumption, not a fit to a real detector.
- Fractions use the Gaussian probability for each event, so they carry no smearing noise.
  Plots use one random draw per event (`--seed`).

## The 2nubb tail

`run_tail.mac` generates only summed energies above 2025 keV and weights each event by
`1 / to_all_events`. The limit must be at least 6 sigma below the window, which the script
checks. It refuses to quote a fraction backed by fewer than 20 effective events.

The tail relies on BxDecay0's numerical spectrum near the endpoint. Treat the leakage
as a model value: it is very sensitive to resolution and has not been validated against data.
