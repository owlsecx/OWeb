

from __future__ import annotations
from .deps import sys
from .banner import banner
from .constants import VERSION
from .help import show_help
from .menu import main_menu
from .ui import C, c

# ════════════════════════════════════════════════════════════════
#   ENTRY POINT
# ════════════════════════════════════════════════════════════════

def main(argv=None) -> int:
    import signal
    args = list(sys.argv[1:] if argv is None else argv)
    if any(item.lower() in ("-h", "--help", "help") for item in args):
        banner()
        show_help()
        return 0
    if any(item in ("--version", "-V") for item in args):
        print(f"OWeb {VERSION}")
        return 0

    def _sig(_signum, _frame):
        print(c("\n\n  ⚠  Interrupted — owlsec.org  🦉\n", C.ORANGE))
        sys.exit(0)

    signal.signal(signal.SIGINT, _sig)
    signal.signal(signal.SIGTERM, _sig)
    try:
        main_menu()
    except KeyboardInterrupt:
        print(c("\n\n  ✔  Terminated — owlsec.org  🦉\n", C.GOLD))
    except SystemExit:
        pass
    except Exception as exc:
        print(c(f"\n  ✘  Fatal: {exc}", C.CRIMSON))
        return 1
    return 0


def main_guard():
    sys.exit(main())
