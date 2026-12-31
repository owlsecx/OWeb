from __future__ import annotations

from .deps import atexit, os, signal, sys, threading
from .cli import build_parser, run_cli
from .help import show_help
from .menu import main_menu
from .ui import C, c


# ════════════════════════════════════════════════════════════════
#   ENTRY POINT
# ════════════════════════════════════════════════════════════════


def single_interrupt() -> None:
    """Make one Ctrl+C count once.

    A packaged program receives it twice, and the second one would break off
    the clean-up that the first one started."""
    armed = True

    def rearm():
        nonlocal armed
        armed = True

    def handler(signum, frame):
        nonlocal armed
        if not armed:           # the second one arrives while the first is raised
            return
        armed = False
        timer = threading.Timer(0.7, rearm)
        timer.daemon = True
        timer.start()
        raise KeyboardInterrupt

    signal.signal(signal.SIGINT, handler)
    atexit.register(signal.signal, signal.SIGINT, signal.SIG_IGN)


def main() -> int:
    single_interrupt()
    try:
        if len(sys.argv) < 2:
            main_menu()
            return 0
        parser = build_parser()
        args = parser.parse_args()
        if args.manual:
            show_help()
            return 0
        return run_cli(args, parser)
    except KeyboardInterrupt:
        print(c("\n\n  ⚠  Interrupted — owlsec.org  🦉\n", C.ORANGE))
        # requests that are still on their way must not hold the program
        sys.stdout.flush()
        os._exit(130)


def main_guard():
    sys.exit(main())
