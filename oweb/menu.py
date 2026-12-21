

from __future__ import annotations
from .deps import sys, time
from .banner import banner
from .full_scan import full_scan
from .help import show_help
from .module_runner import run_single
from .session import get_url
from .ui import C, c, term_width
from .ui_helpers import clear, err, pause

# ════════════════════════════════════════════════════════════════
#   MAIN MENU
# ════════════════════════════════════════════════════════════════

def main_menu():
    while True:
        clear()
        banner()

        print(f"  {c('[1]', C.MAGENTA, C.BOLD)}  {c('Full Scan         ', C.WHITE)}  {c('─ All modules + security score + report', C.DGRAY)}")
        print(f"  {c('[2]', C.LIME)}  {c('HTTP Headers      ', C.WHITE)}  {c('─ Security header analysis', C.DGRAY)}")
        print(f"  {c('[3]', C.LIME)}  {c('SSL / TLS         ', C.WHITE)}  {c('─ Certificate, cipher, expiry', C.DGRAY)}")
        print(f"  {c('[4]', C.LIME)}  {c('Technologies      ', C.WHITE)}  {c('─ CMS, frameworks, analytics, WAF', C.DGRAY)}")
        print(f"  {c('[5]', C.LIME)}  {c('Cookies           ', C.WHITE)}  {c('─ Cookie security flags', C.DGRAY)}")
        print(f"  {c('[6]', C.LIME)}  {c('Redirects         ', C.WHITE)}  {c('─ Full redirect chain', C.DGRAY)}")
        print(f"  {c('[7]', C.YELLOW)}  {c('Open Ports        ', C.WHITE)}  {c('─ Multi-threaded port scan', C.DGRAY)}")
        print(f"  {c('[8]', C.YELLOW)}  {c('Robots & Sitemap  ', C.WHITE)}  {c('─ robots.txt and sitemap.xml', C.DGRAY)}")
        print(f"  {c('[9]', C.CYAN)}  {c('DNS Records       ', C.WHITE)}  {c('─ A · AAAA · MX · NS · TXT · CNAME', C.DGRAY)}")
        print(f"  {c('[W]', C.PURPLE)}  {c('WHOIS             ', C.WHITE)}  {c('─ Domain registration & expiry', C.DGRAY)}")
        print()
        print(f"  {c('[H]', C.GOLD)}  {c('Help              ', C.WHITE)}  {c('─ Full guide, scoring, tips', C.DGRAY)}")
        print(f"  {c('[0]', C.CRIMSON)}  {c('Exit', C.WHITE)}")
        print()
        print(c("─" * min(term_width(), 80), C.CYAN))

        try:
            choice = input(c("\n  [»] ", C.GOLD) + c("Select option: ", C.WHITE)).strip().upper()
        except (EOFError, KeyboardInterrupt):
            choice = "0"

        if choice == "0":
            print(c("\n  ✔  Goodbye — owlsec.org  🦉\n", C.LIME))
            sys.exit(0)

        if choice == "H":
            clear(); banner(); show_help(); pause(); continue

        valid = {"1","2","3","4","5","6","7","8","9","W"}
        if choice not in valid:
            err("Invalid option — use [0-9], [W], or [H]")
            time.sleep(1)
            continue

        url = get_url()
        if not url:
            err("No URL entered."); pause(); continue

        print()
        if choice == "1":
            full_scan(url)
        else:
            run_single(choice, url)

        pause()
