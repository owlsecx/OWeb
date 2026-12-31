from __future__ import annotations

from .deps import sys, threading
from .ui import C, c


# ════════════════════════════════════════════════════════════════
#   SPINNER
# ════════════════════════════════════════════════════════════════


class Spinner:
    """with Spinner("Working"): … — it also ends when the work fails."""
    FRAMES = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]

    def __init__(self, label="Working"):
        self.label = label
        self._stop = threading.Event()
        self._t    = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        i = 0
        while not self._stop.wait(0.08):
            print(c(f"\r  {self.FRAMES[i % len(self.FRAMES)]}  {self.label} …", C.TEAL), end="", flush=True)
            i += 1
        print("\r" + " " * 60 + "\r", end="", flush=True)

    def __enter__(self):
        if sys.stdout.isatty():
            self._t.start()
        return self

    def __exit__(self, *_):
        self._stop.set()
        if self._t.is_alive():
            self._t.join()
