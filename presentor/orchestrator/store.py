"""Run history: an index in SQLite and one folder per run."""
import json
import shutil
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .settings import RunSettings

# queued -> running -> done | failed | cancelled | interrupted
FINISHED = ("done", "failed", "cancelled", "interrupted")


@dataclass(frozen=True)
class Run:
    id: int
    name: str
    status: str
    settings: RunSettings
    progress: int      # events started so far, approximate while running
    created: str
    message: str
    folder: Path
    build: str         # fingerprint of the simulator that ran it, "" if unknown

    @property
    def data_file(self):
        return self.folder / "events.root"

    @property
    def log_file(self):
        return self.folder / "log.txt"


class Store:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS runs ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, status TEXT NOT NULL,"
                "settings TEXT NOT NULL, progress INTEGER NOT NULL DEFAULT 0,"
                "cancel INTEGER NOT NULL DEFAULT 0, created TEXT NOT NULL,"
                "message TEXT NOT NULL DEFAULT '', build TEXT NOT NULL DEFAULT '')"
            )
            # Databases from before phase 5 lack the column.
            if "build" not in {row["name"] for row in db.execute("PRAGMA table_info(runs)")}:
                db.execute("ALTER TABLE runs ADD COLUMN build TEXT NOT NULL DEFAULT ''")

    @contextmanager
    def _db(self):
        db = sqlite3.connect(self.root / "runs.db", timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:  # commits, or rolls back on error
                yield db
        finally:
            db.close()

    def folder(self, run_id):
        return self.root / f"{run_id:04d}"

    def _run(self, row):
        return Run(row["id"], row["name"], row["status"],
                   RunSettings(**json.loads(row["settings"])), row["progress"],
                   row["created"], row["message"], self.folder(row["id"]), row["build"])

    def add(self, settings, name=""):
        created = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._db() as db:
            run_id = db.execute(
                "INSERT INTO runs (name, status, settings, created) VALUES (?, 'queued', ?, ?)",
                (name, json.dumps(settings.to_dict()), created),
            ).lastrowid
        folder = self.folder(run_id)
        folder.mkdir(exist_ok=True)
        (folder / "settings.json").write_text(json.dumps(settings.to_dict(), indent=2) + "\n")
        (folder / "run.mac").write_text(settings.macro())
        return self.get(run_id)

    def get(self, run_id):
        with self._db() as db:
            row = db.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        if row is None:
            raise KeyError(f"no run {run_id}")
        return self._run(row)

    def list(self, status=None):
        query = "SELECT * FROM runs" + (" WHERE status = ?" if status else "") + " ORDER BY id"
        with self._db() as db:
            rows = db.execute(query, (status,) if status else ()).fetchall()
        return [self._run(row) for row in rows]

    def update(self, run_id, **fields):
        assert set(fields) <= {"status", "progress", "message", "build"}
        names = ", ".join(f"{name} = ?" for name in fields)
        with self._db() as db:
            db.execute(f"UPDATE runs SET {names} WHERE id = ?", (*fields.values(), run_id))

    def claim(self, run_id):
        """Mark a queued run as running. False if it was cancelled or deleted meanwhile."""
        with self._db() as db:
            return db.execute("UPDATE runs SET status = 'running' WHERE id = ? AND status = 'queued'",
                              (run_id,)).rowcount == 1

    def request_cancel(self, run_id):
        run = self.get(run_id)
        if run.status in FINISHED:
            raise ValueError(f"run {run_id} is already {run.status}")
        with self._db() as db:
            db.execute("UPDATE runs SET cancel = 1 WHERE id = ?", (run_id,))
            # A queued run has no process to stop.
            db.execute("UPDATE runs SET status = 'cancelled' WHERE id = ? AND status = 'queued'",
                       (run_id,))

    def cancel_requested(self, run_id):
        with self._db() as db:
            return bool(db.execute("SELECT cancel FROM runs WHERE id = ?", (run_id,)).fetchone()[0])

    def delete(self, run_id):
        self.get(run_id)  # raises for an unknown run
        with self._db() as db:
            # One statement, so the worker cannot start the run in between.
            gone = db.execute("DELETE FROM runs WHERE id = ? AND status != 'running'",
                              (run_id,)).rowcount
        if not gone:
            raise ValueError("cancel the run before deleting it")
        shutil.rmtree(self.folder(run_id), ignore_errors=True)
