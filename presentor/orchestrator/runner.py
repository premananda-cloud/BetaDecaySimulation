"""Starts the simulator for queued runs, one at a time."""
import fcntl
import re
import subprocess
import time
from contextlib import contextmanager

PROGRESS = re.compile(rb"--> Event \d+ starts")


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

    def work(self, on_update=None):
        """Run everything queued. Returns False if another worker is already doing so."""
        with _single_worker(self.store) as alone:
            if not alone:
                return False
            # We hold the lock, so anything still marked running was cut off.
            for run in self.store.list("running"):
                self.store.update(run.id, status="interrupted", message="the worker stopped")
            while queued := self.store.list("queued"):
                self._execute(queued[0], on_update)
        return True

    def _execute(self, run, on_update):
        if not self.simulator.is_file():
            self.store.update(run.id, status="failed",
                              message="simulator not built, run scripts/build.sh")
            return
        self.store.update(run.id, status="running")
        with open(run.log_file, "wb") as log:
            process = subprocess.Popen([self.simulator, "run.mac"], cwd=run.folder,
                                       stdout=log, stderr=subprocess.STDOUT)
        try:
            cancelled = self._watch(run, process, on_update)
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
                              message=f"exit code {process.returncode}, see log.txt")
        if on_update:
            on_update(self.store.get(run.id))

    def _watch(self, run, process, on_update):
        seen, pending = 0, b""
        with open(run.log_file, "rb") as log:
            while process.poll() is None:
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
