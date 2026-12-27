"""Command line for the orchestrator. Run through scripts/bbrun.sh."""
import argparse
import sys
from pathlib import Path

from .runner import Runner
from .settings import MODES, RunSettings
from .store import Store

ROOT = Path(__file__).resolve().parents[2]


def describe(run):
    s = run.settings
    return (f"{run.id:>4}  {run.status:<11} {s.mode:<6} {s.events:>9} events  "
            f"r {s.radius_cm:g} cm, h {s.height_cm:g} cm  seed {s.seed}  {run.name}")


def progress(run):
    if run.status == "running":
        print(f"  run {run.id}: {100 * run.progress // run.settings.events}%", flush=True)
    else:
        print(f"  run {run.id}: {run.status} {run.message}".rstrip())


def parse():
    parser = argparse.ArgumentParser(prog="bbrun", description=__doc__)
    parser.add_argument("--runs", type=Path, default=ROOT / "runs", help="where runs are stored")
    parser.add_argument("--simulator", type=Path, default=ROOT / "build" / "BetaDecaySimulation")
    commands = parser.add_subparsers(dest="command", required=True)

    defaults = RunSettings()
    for command, text in (("run", "queue a run and execute the queue"), ("add", "queue a run")):
        new = commands.add_parser(command, help=text)
        new.add_argument("--name", default="")
        new.add_argument("--mode", choices=MODES, default=defaults.mode)
        new.add_argument("--events", type=int, default=defaults.events)
        new.add_argument("--radius", type=float, default=defaults.radius_cm, help="cm")
        new.add_argument("--height", type=float, default=defaults.height_cm, help="cm")
        new.add_argument("--seed", type=int, default=defaults.seed)
        new.add_argument("--threads", type=int, default=defaults.threads)
        new.add_argument("--esum-min", type=float, default=0.0, help="keV, 2nubb tail only")

    commands.add_parser("work", help="execute the queue")
    commands.add_parser("list", help="show all runs")
    for command in ("show", "cancel", "delete"):
        commands.add_parser(command).add_argument("id", type=int)
    return parser.parse_args()


def main():
    args = parse()
    store = Store(args.runs)
    runner = Runner(store, args.simulator.resolve())

    if args.command in ("run", "add"):
        settings = RunSettings(args.mode, args.events, args.radius, args.height,
                               args.seed, args.threads, args.esum_min)
        run = store.add(settings, args.name)
        print(f"run {run.id} queued in {run.folder}")
    if args.command in ("run", "work"):
        if not runner.work(progress):
            print("another worker is busy and will pick up queued runs")
        elif args.command == "run" and store.get(run.id).status != "done":
            return 1
    elif args.command == "list":
        for item in store.list():
            print(describe(item))
    elif args.command == "show":
        item = store.get(args.id)
        print(describe(item))
        print(f"created {item.created}\nfolder  {item.folder}\n{item.message}".rstrip())
    elif args.command == "cancel":
        store.request_cancel(args.id)
    elif args.command == "delete":
        store.delete(args.id)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError) as error:
        sys.exit(f"error: {error.args[0]}")
    except KeyboardInterrupt:
        sys.exit(130)
