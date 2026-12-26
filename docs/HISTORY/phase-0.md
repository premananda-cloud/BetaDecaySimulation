# Phase 0: setup and refactor (December 2026)

## Changed

- Dependencies now come from conda-forge, pinned in `environment.yml`.
- Added setup, build and run scripts.
- Macros moved to `simulator/macros/`.
- Batch mode no longer opens a display.
- Fixed a startup crash: `G4_CARBON` is not a Geant4 material, `G4_C` is.
- Rewrote the README and `.gitignore`.

## Removed

All of it is still in the `vBUp` tag, at the old paths.

| Removed | Why |
|---|---|
| `files/` (includes `files.zip` with a fuller, unused generator) | Old archive |
| `docs/*.md`, `FINAL_MISSING_FILES.md` | Outdated or duplicated |
| `sumarry/`, `Architecture.ini` | Described things the code did not do |
| `include/BetaDecayConsole.h` | Unused (was `BetaDecay.h`) |
| `.igntui.cfg.toml` | `.gitignore` is now maintained by hand |

To read an old file:

```bash
git show vBUp:files/files.zip > /tmp/files.zip
```
