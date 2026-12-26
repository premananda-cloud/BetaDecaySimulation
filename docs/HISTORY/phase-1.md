# Phase 1: decay generator (December 2026)

## Changed

- Decays now come from BxDecay0 (`PrimaryGeneratorAction`).
- Isotope and mode are set from macros (`/bb/...`).
- Results are written to a ROOT file instead of a text summary.
- Macros now call `/run/initialize` themselves.
- Added an end-to-end test; `python`, `numpy` and `uproot` joined the environment.

## Removed

`BetaDecay.hh` and `BetaDecay.cc` (hand-written placeholder generator). See the `vBUp` tag.
