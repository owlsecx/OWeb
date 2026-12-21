

from __future__ import annotations
from .deps import os, re

# ════════════════════════════════════════════════════════════════
#   COLORS
# ════════════════════════════════════════════════════════════════

class C:
    RED      = "\033[91m"
    GREEN    = "\033[92m"
    YELLOW   = "\033[93m"
    BLUE     = "\033[94m"
    MAGENTA  = "\033[95m"
    CYAN     = "\033[96m"
    WHITE    = "\033[97m"
    BOLD     = "\033[1m"
    DIM      = "\033[2m"
    ITALIC   = "\033[3m"
    UNDERLINE= "\033[4m"
    ORANGE   = "\033[38;5;208m"
    PURPLE   = "\033[38;5;141m"
    TEAL     = "\033[38;5;87m"
    GOLD     = "\033[38;5;220m"
    CRIMSON  = "\033[38;5;196m"
    LIME     = "\033[38;5;154m"
    PINK     = "\033[38;5;213m"
    GRAY     = "\033[38;5;245m"
    DGRAY    = "\033[38;5;238m"
    RESET    = "\033[0m"

def c(text, *styles) -> str:
    return "".join(styles) + str(text) + C.RESET

def strip_ansi(s: str) -> str:
    return re.sub(r'\033\[[0-9;]*m', '', s)

def term_width() -> int:
    try:
        return max(80, os.get_terminal_size().columns)
    except Exception:
        return 100
