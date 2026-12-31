

from __future__ import annotations
from .deps import time
from .banner import banner
from .compare import compare_scans, load_scan, print_changes
from .full_scan import full_scan, run_single
from .help import show_help
from .session import get_url
from .ui import C, c, term_width
from .ui_helpers import _prompt, clear, err, nfo, pause, print_header

# ════════════════════════════════════════════════════════════════
#   MAIN MENU
# ════════════════════════════════════════════════════════════════

def main_menu():
    while True:
        clear()
        banner()

        print(f"  {c('[1]', C.MAGENTA, C.BOLD)}  {c('Full Scan         ', C.WHITE)}  {c('─ All modules + security score + report', C.DGRAY)}")
        print(f"  {c('[2]', C.LIME)}  {c('HTTP Headers      ', C.WHITE)}  {c('─ Security header analysis', C.DGRAY)}")
        print(f"  {c('[3]', C.LIME)}  {c('SSL / TLS         ', C.WHITE)}  {c('─ Certificate, trust, cipher, expiry', C.DGRAY)}")
        print(f"  {c('[4]', C.LIME)}  {c('Technologies      ', C.WHITE)}  {c('─ CMS, frameworks, analytics, WAF', C.DGRAY)}")
        print(f"  {c('[5]', C.LIME)}  {c('Cookies           ', C.WHITE)}  {c('─ Cookie security flags', C.DGRAY)}")
        print(f"  {c('[6]', C.LIME)}  {c('Redirects         ', C.WHITE)}  {c('─ Full redirect chain', C.DGRAY)}")
        print(f"  {c('[7]', C.YELLOW)}  {c('Open Ports        ', C.WHITE)}  {c('─ Multi-threaded port scan', C.DGRAY)}")
        print(f"  {c('[8]', C.YELLOW)}  {c('Robots & Sitemap  ', C.WHITE)}  {c('─ robots.txt and sitemap.xml', C.DGRAY)}")
        print(f"  {c('[9]', C.CYAN)}  {c('DNS Records       ', C.WHITE)}  {c('─ A · AAAA · MX · NS · TXT · CNAME', C.DGRAY)}")
        print(f"  {c('[W]', C.PURPLE)}  {c('WHOIS             ', C.WHITE)}  {c('─ Domain registration & expiry', C.DGRAY)}")
        print(f"  {c('[C]', C.PURPLE)}  {c('Compare Scans     ', C.WHITE)}  {c('─ What changed between two JSON reports', C.DGRAY)}")
        print()
        print(f"  {c('[H]', C.GOLD)}  {c('Help              ', C.WHITE)}  {c('─ Full guide, scoring, tips', C.DGRAY)}")
        print(f"  {c('[0]', C.CRIMSON)}  {c('Exit', C.WHITE)}")
        print()
        print(c("─" * min(term_width(), 80), C.CYAN))

        try:
            choice = input(c("\n  [»] ", C.GOLD) + c("Select option: ", C.WHITE)).strip().upper()
        except EOFError:
            choice = "0"
        if choice == "0":
            print(c("\n  ✔  Goodbye — owlsec.org  🦉\n", C.LIME))
            return
        names = {"2": "headers", "3": "ssl", "4": "tech", "5": "cookies", "6": "redirects", "7": "ports",
                 "8": "robots", "9": "dns", "W": "whois"}
        if choice not in {"1", "H", "C", *names}:
            err("Invalid option — use [0-9], [W], [C] or [H]")
            time.sleep(1)
            continue
        try:
            if choice == "H":
                clear(); banner(); show_help()
            elif choice == "C":
                compare_menu()
            else:
                url = get_url()
                if url:
                    print()
                    full_scan(url) if choice == "1" else run_single(names[choice], url)
        except KeyboardInterrupt:
            print()
            err("Cancelled.")
        except EOFError:
            print()
        pause()


def compare_menu():
    print_header("Compare Two Scans")
    nfo("Both files are JSON reports saved by OWeb.")
    try:
        old, new = (load_scan(_prompt(f"{name} report").strip("'\"")) for name in ("Older", "Newer"))
        print_changes(compare_scans(old, new))
    except ValueError as e:
        err(str(e))
