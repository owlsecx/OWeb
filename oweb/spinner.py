

from __future__ import annotations
from .deps import threading, time
from .ui import C, c
from .ui_helpers import ok

# ════════════════════════════════════════════════════════════════
#   SPINNER
# ════════════════════════════════════════════════════════════════

class Spinner:
    FRAMES = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]

    def __init__(self, label="Working"):
        self.label  = label
        self._stop  = threading.Event()
        self._t     = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        i = 0
        while not self._stop.is_set():
            print(c(f"\r  {self.FRAMES[i % len(self.FRAMES)]}  {self.label} …", C.TEAL), end="", flush=True)
            i += 1
            time.sleep(0.08)

    def start(self): self._t.start()

    def stop(self, ok_msg=""):
        self._stop.set()
        self._t.join()
        print("\r" + " " * 60 + "\r", end="", flush=True)
        if ok_msg:
            ok(ok_msg)
