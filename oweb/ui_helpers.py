

from __future__ import annotations
from .deps import datetime, os, sys
from .ui import C, c, strip_ansi, term_width

# ════════════════════════════════════════════════════════════════
#   UI HELPERS
# ════════════════════════════════════════════════════════════════

def clear():
    if os.environ.get("OWEB_NO_CLEAR"):
        return
    if os.name == "nt":
        os.system("cls")
        return
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()

def pause():
    try:
        input(c("\n  [↩] Press Enter to return to menu … ", C.GOLD))
    except (EOFError, KeyboardInterrupt):
        print()

def print_header(title: str, subtitle: str = ""):
    w = min(term_width(), 80)
    print()
    print(c("╔" + "═" * (w - 2) + "╗", C.CYAN, C.BOLD))
    pad = w - 2 - 2 - len(strip_ansi(title))
    print(c("║", C.CYAN) + c("  " + title, C.GOLD, C.BOLD) + " " * max(0, pad) + c("║", C.CYAN))
    if subtitle:
        pad2 = w - 2 - 2 - len(subtitle)
        print(c("║", C.CYAN) + c("  " + subtitle, C.GRAY) + " " * max(0, pad2) + c("║", C.CYAN))
    print(c("╚" + "═" * (w - 2) + "╝", C.CYAN, C.BOLD))
    print()

def section_line(title: str):
    print()
    print(c("  ┌─ ", C.CYAN) + c(title, C.GOLD, C.BOLD))

def divider(ch="─", clr=C.DGRAY):
    print(c("  " + ch * (min(term_width(), 78) - 2), clr))

def ok(msg):   print("  " + c("  ✔  ", C.LIME, C.BOLD)   + c(msg, C.WHITE))
def err(msg):  print("  " + c("  ✘  ", C.CRIMSON, C.BOLD) + c(msg, C.RED))
def warn(msg): print("  " + c("  ⚠  ", C.ORANGE, C.BOLD)  + c(msg, C.YELLOW))
def nfo(msg):  print("  " + c("  ●  ", C.TEAL)             + c(msg, C.GRAY))

def row(key: str, val, kw: int = 22, vc=None):
    pad = kw - len(strip_ansi(str(key)))
    print("  " + c("│ ", C.CYAN) +
          c(str(key) + ":" + " " * max(pad, 1), C.CYAN) +
          c(str(val), vc or C.WHITE))

def score_badge(score: int) -> str:
    if score >= 80: return c(f"[{score}/100]  EXCELLENT", C.LIME,   C.BOLD)
    if score >= 60: return c(f"[{score}/100]  GOOD",      C.CYAN,   C.BOLD)
    if score >= 40: return c(f"[{score}/100]  FAIR",      C.YELLOW, C.BOLD)
    return              c(f"[{score}/100]  POOR",          C.CRIMSON,C.BOLD)

def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def ts_compact() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def _prompt(label: str, default: str = "") -> str:
    hint = f" [{c(default, C.DGRAY)}]" if default else ""
    try:
        val = input(c("  [»] ", C.GOLD) + c(label, C.WHITE) + hint + c(": ", C.GOLD)).strip()
    except (EOFError, KeyboardInterrupt):
        return default
    return val if val else default

def _prompt_bool(label: str, default: bool = False) -> bool:
    d   = c("Y", C.GREEN) + c("/n", C.DGRAY) if default else c("y", C.DGRAY) + c("/N", C.CRIMSON)
    try:
        raw = input(c("  [»] ", C.GOLD) + c(f"{label} [", C.WHITE) + d + c("]: ", C.WHITE)).strip().lower()
    except (EOFError, KeyboardInterrupt):
        return default
    if not raw: return default
    return raw in ("y", "yes", "1", "true")
