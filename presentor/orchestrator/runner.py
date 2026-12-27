"""Starts the simulator for queued runs, one at a time."""
import fcntl
import hashlib
import re
import subprocess
import threading
import time
from contextlib import contextmanager
from pathlib import Path

PROGRESS = re.compile(rb"--> Event \d+ starts")


def fingerprint(simulator):
    """Identifies what produces results: the program and the pinned dependencies."""
    digest = hashlib.sha256()
    for path in (Path(simulator), Path(simulator).parent.parent / "environment.yml"):
        if path.is_file():
            digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def explain(returncode, log_path):
    """Says what went wrong and what to do about it, in plain words."""
    try:
        log = Path(log_path).read_bytes()[-20000:].decode(errors="replace")
    except OSError:
        log = ""
    if "No space left on device" in log:
        return "The disk is full. Delete old runs or free some space, then run again."
    if returncode == -9 or "std::bad_alloc" in log:
        return "The computer ran out of memory, or the program was killed. Try fewer events."
    if "Cannot set up" in log:
        return "The decay generator could not start with these settings. Check the log."
    if "error while loading shared libraries" in log or "G4ENSDFSTATEDATA" in log:
        return "Part of the installation is missing. Run scripts/setup.sh, then try again."
    return (f"The simulator stopped unexpectedly (code {returncode}). Rebuild it with "
            "scripts/build.sh --clean and run again. If it repeats, keep the log.")


@contextmanager
def _single_worker(store):
    """Yields True if this process is the only one running simulations."""
    with open(store.root / "worker.lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
            return
        yield True  # the lock is released when the file closes


class Runner:
    def __init__(self, store, simulator, poll_seconds=0.2):
        self.store = store
        self.simulator = simulator
        self.poll_seconds = poll_seconds
        self.stopping = threading.Event()  # set to stop the current run and the queue

    def recover(self):
        """Mark runs left "running" by a worker that died. Safe to call at any time."""
        with _single_worker(self.store) as alone:
            if alone:
                self._mark_stale()

    def _mark_stale(self):
        for run in self.store.list("running"):
            self.store.update(run.id, status="interrupted", message="the worker stopped")

    def work(self, on_update=None):
        """Run everything queued. Returns False if another worker is already doing so."""
        with _single_worker(self.store) as alone:
            if not alone:
                return False
            # We hold the lock, so anything still marked running was cut off.
            self._mark_stale()
            while not self.stopping.is_set() and (queued := self.store.list("queued")):
                if self.store.claim(queued[0].id):
                    self._execute(queued[0], on_update)
        return True

    def _execute(self, run, on_update):
        if not self.simulator.is_file():
            self.store.update(run.id, status="failed",
                              message="The simulator is not built. Run scripts/build.sh.")
            return
        self.store.update(run.id, build=fingerprint(self.simulator))
        with open(run.log_file, "wb") as log:
            process = subprocess.Popen([self.simulator, "run.mac"], cwd=run.folder,
                                       stdout=log, stderr=subprocess.STDOUT)
        try:
            cancelled = self._watch(run, process, on_update)
            if self.stopping.is_set() and process.returncode != 0:
                self.store.update(run.id, status="interrupted", message="the server stopped")
                return
        except BaseException:
            process.kill()
            process.wait()
            self.store.update(run.id, status="interrupted", message="stopped by the user")
            raise

        if cancelled:
            run.data_file.unlink(missing_ok=True)  # a partial file is not a result
            self.store.update(run.id, status="cancelled")
        elif process.returncode == 0 and run.data_file.is_file():
            self.store.update(run.id, status="done", progress=run.settings.events)
        else:
            self.store.update(run.id, status="failed",
                              message=explain(process.returncode, run.log_file))
        if on_update:
            on_update(self.store.get(run.id))

    def _watch(self, run, process, on_update):
        seen, pending = 0, b""
        with open(run.log_file, "rb") as log:
            while process.poll() is None:
                if self.stopping.is_set():
                    process.kill()
                    process.wait()
                    return False
                if self.store.cancel_requested(run.id):
                    process.kill()
                    process.wait()
                    return True
                # Count complete lines only; keep a half-written one for next time.
                complete, _, pending = (pending + log.read()).rpartition(b"\n")
                found = len(PROGRESS.findall(complete))
                if found:
                    seen += found
                    progress = min(run.settings.events, seen * run.settings.progress_interval)
                    self.store.update(run.id, progress=progress)
                    if on_update:
                        on_update(self.store.get(run.id))
                time.sleep(self.poll_seconds)
        return False
