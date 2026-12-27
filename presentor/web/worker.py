"""Executes the queue in a background thread while the server stays responsive."""
import logging
import threading


class Worker:
    def __init__(self, runner):
        self.runner = runner
        self._lock = threading.Lock()
        self._thread = None
        self._wanted = False

    def start(self):
        """Ask for the queue to be executed. Harmless if it already is."""
        with self._lock:
            self._wanted = True
            if self._thread is None:
                self._thread = threading.Thread(target=self._loop, daemon=True)
                self._thread.start()

    def _loop(self):
        while True:
            with self._lock:
                if not self._wanted or self.runner.stopping.is_set():
                    self._thread = None
                    return
                self._wanted = False
            try:
                self.runner.work()
            except Exception:  # keep the server usable and leave a trace
                logging.exception("the worker failed")

    def stop(self):
        self.runner.stopping.set()
        thread = self._thread
        if thread:
            thread.join(timeout=10)
