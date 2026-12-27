# Orchestrator

Describes, runs and stores simulations. Plain Python with no web code, so the web
interface will call the same functions as the command line.

```bash
scripts/bbrun.sh run --mode 0nubb --events 20000 --name first   # queue and execute
scripts/bbrun.sh add --radius 2 --height 4                      # queue only
scripts/bbrun.sh work                                           # execute the queue
scripts/bbrun.sh list
scripts/bbrun.sh show 1
scripts/bbrun.sh cancel 1      # from a second terminal while it runs
scripts/bbrun.sh delete 1
```

## Parts

| File | Job |
|---|---|
| `settings.py` | Checks values and writes the macro |
| `store.py` | SQLite index and run folders |
| `runner.py` | Runs the queue, progress, cancel |
| `study.py` | Vary one setting, find runs that can be reused |
| `cli.py` | Command line |

## A run folder

`runs/0001/` holds `settings.json`, `run.mac`, `log.txt` and `events.root`.

## States

`queued` → `running` → `done`, `failed`, `cancelled` or `interrupted`.

Only one worker runs simulations at a time. Progress is approximate while running.
Ctrl+C marks the current run `interrupted`. The worker lock uses `fcntl`, so this
needs Linux, macOS or WSL.
