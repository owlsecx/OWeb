

from __future__ import annotations
from .constants import VERSION
from .ui import C, c, term_width

# ════════════════════════════════════════════════════════════════
#   BANNER
# ════════════════════════════════════════════════════════════════

def banner():
    logo = [
        r"   ██████╗ ██╗    ██╗███████╗██████╗ ",
        r"  ██╔═══██╗██║    ██║██╔════╝██╔══██╗",
        r"  ██║   ██║██║ █╗ ██║█████╗  ██████╔╝",
        r"  ██║   ██║██║███╗██║██╔══╝  ██╔══██╗",
        r"  ╚██████╔╝╚███╔███╔╝███████╗██████╔╝",
        r"   ╚═════╝  ╚══╝╚══╝ ╚══════╝╚═════╝ ",
    ]
    print()
    for line in logo:
        print(c(line, C.CYAN, C.BOLD))
    print()
    print(c("  Web Recon & Security Analysis Suite", C.TEAL, C.BOLD) + "   " + c(f"{VERSION}  ·  owlsec.org", C.GRAY))
    print(c("  Headers · SSL · Tech · Cookies · Ports · DNS · Score · Report", C.DGRAY))
    print()
    print(
        c("  Developer : ", C.DGRAY) + c("khaled.s.haddad", C.GOLD, C.BOLD) +
        c("   |   Website : ", C.DGRAY) + c("owlsec.org", C.GOLD, C.BOLD) +
        c("   |   ", C.DGRAY) + c("AUTHORISED USE ONLY", C.CRIMSON, C.BOLD)
    )
    print(c("─" * min(term_width(), 80), C.CYAN, C.BOLD))
    print()
