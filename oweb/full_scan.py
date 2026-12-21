

from __future__ import annotations
from .mod_cookies import analyze_cookies
from .mod_dns import analyze_dns
from .mod_headers import analyze_headers
from .mod_ports import scan_ports
from .mod_redirects import analyze_redirects
from .mod_robots import check_robots_sitemap
from .mod_ssl import analyze_ssl
from .mod_tech import detect_technologies
from .output import prompt_output
from .scoring import compute_final_score, print_posture
from .ui import C, c
from .ui_helpers import divider, row, score_badge, warn

# ════════════════════════════════════════════════════════════════
#   FULL SCAN
# ════════════════════════════════════════════════════════════════

def full_scan(url: str):
    report_data: dict = {"_scores": {}}

    print()
    print(c(f"  ══ Full Scan: {url} ══", C.CYAN, C.BOLD))
    divider("═", C.CYAN)

    modules = [
        ("HTTP Headers",    lambda: analyze_headers(url, report_data)),
        ("SSL / TLS",       lambda: analyze_ssl(url, report_data)),
        ("Technologies",    None),   # needs resp from headers
        ("Cookies",         None),   # needs resp from headers
        ("Redirects",       lambda: analyze_redirects(url, report_data)),
        ("Open Ports",      lambda: scan_ports(url, report_data)),
        ("Robots & Sitemap",lambda: check_robots_sitemap(url, report_data)),
        ("DNS Records",     lambda: analyze_dns(url, report_data)),
    ]

    resp = None
    for i, (name, fn) in enumerate(modules, 1):
        print()
        print(c(f"  ── [{i}/{len(modules)}]  {name} ──", C.GOLD))

        if name == "HTTP Headers":
            resp = analyze_headers(url, report_data)
        elif name == "Technologies":
            if resp:
                detect_technologies(resp, report_data)
            else:
                warn("Skipping tech detection (no HTTP response)")
        elif name == "Cookies":
            if resp:
                analyze_cookies(resp, report_data)
            else:
                warn("Skipping cookie analysis (no HTTP response)")
        elif fn:
            fn()

    final_score = compute_final_score(report_data)

    print()
    print(c("  ╔══════════════════════════════════════════════╗", C.CYAN, C.BOLD))
    print(c("  ║", C.CYAN) + c("         FINAL SECURITY SCORE               ", C.GOLD, C.BOLD) + c("║", C.CYAN))
    print(c("  ╚══════════════════════════════════════════════╝", C.CYAN, C.BOLD))
    print()
    row("Target",  url[:65])
    row("Score",   score_badge(final_score))
    row("Modules", str(len(modules)))
    print_posture(report_data)
    print()

    prompt_output(url, report_data)
