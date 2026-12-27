# Phase 3 Plan: Energy Resolution and Region of Interest

## Goal

Turn ideal deposited energy into measured-like energy, then compare the 0νββ peak with the 2νββ tail around Qββ = 2039 keV.

## Where it lives

The simulator keeps writing the ideal `edep_keV`. Resolution and cuts are applied afterwards in Python, in a new `analysis/` folder. You can then change the resolution without re-running Geant4, and the raw output stays unchanged.

## Resolution model

Gaussian smearing with an energy-dependent width:

- `FWHM(E) = sqrt(a + b·E)` and `sigma = FWHM / 2.355`
- Default: 2.5 keV FWHM at Qββ, the LEGEND-200 design goal. Its measured combined average is 2.47 ± 0.08 keV ([calibration paper](https://arxiv.org/html/2605.22479v2)).
- `a` and `b` are configurable. The split between them is our assumption unless taken from a published fit.
- The random seed is fixed and configurable.
- Events with no deposit stay at zero.

## Region of interest

Default window: Qββ ± FWHM/2, one FWHM wide. Width is configurable.

## The 2νββ tail problem

Decays near the endpoint are so rare that ordinary runs will put none in the window (the highest of 20,000 was 1818 keV).

- BxDecay0 can restrict generation to a summed-energy range. We add `/bb/esum_min`, for example 1900 keV.
- It also reports the factor linking the restricted sample to all decays. We store it with the output so counts can be weighted correctly.
- The lower limit must sit well below the window, because smearing moves events upwards.

## Tasks

1. Add the energy range setting and weight to the simulator, and confirm it works for Ge-76.
2. Write the smearing and window functions.
3. Compute 0νββ signal efficiency (containment and window together).
4. Compute the fraction of all 2νββ decays that land in the window.
5. Plot both spectra, full range and zoomed on Qββ.
6. Add tests, update the docs, add `matplotlib` and pin the Python version in `environment.yml`.

## Done when

- The smeared width of the 0νββ peak matches the requested FWHM within statistical error.
- The 0νββ efficiency is close to containment (0.927) times the Gaussian fraction inside ±FWHM/2 (0.761), about 0.71.
- The restricted 2νββ sample, after weighting, agrees with a full sample where their ranges overlap.
- Results are reproducible with the same seeds.

## Comparing the two modes

Plotting each mode normalised on its own needs no extra input. Showing them on one scale of expected counts needs half-lives and exposure:

- 2νββ: use a published measured value, cited in the config.
- 0νββ: unobserved, so it is a user-chosen assumption and labelled as one.

## Not in this phase

Dead layer, pulse shape discrimination, backgrounds and half-life sensitivity.

## Open decision

Should Phase 3 include the expected-counts comparison, or only efficiency and leakage fractions?
