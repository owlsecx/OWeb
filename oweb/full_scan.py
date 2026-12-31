from __future__ import annotations

from .deps import List, Optional, requests
from .mod_cookies import analyze_cookies
from .mod_dns import analyze_dns
from .mod_headers import analyze_headers
from .mod_ports import scan_ports
from .mod_redirects import analyze_redirects
from .mod_robots import check_robots_sitemap
from .mod_ssl import analyze_ssl
from .mod_tech import detect_technologies
from .mod_whois import analyze_whois
from .output import prompt_output
from .scoring import compute_final_score, print_posture
from .session import fetch, reason_of
from .spinner import Spinner
from .ui import C, c
from .ui_helpers import _prompt_bool, divider, err, now_str, row, score_badge, warn


# ════════════════════════════════════════════════════════════════
#   SCAN  (all modules or a choice of them)
# ════════════════════════════════════════════════════════════════


# name for the command line: (title, function, needs the page that was fetched)
MODULES = {
    "headers":   ("HTTP Headers",     analyze_headers,       False),
    "ssl":       ("SSL / TLS",        analyze_ssl,           False),
    "tech":      ("Technologies",     detect_technologies,   True),
    "cookies":   ("Cookies",          analyze_cookies,       True),
    "redirects": ("Redirects",        analyze_redirects,     False),
    "ports":     ("Open Ports",       scan_ports,            False),
    "robots":    ("Robots & Sitemap", check_robots_sitemap,  False),
    "dns":       ("DNS Records",      analyze_dns,           False),
    "whois":     ("WHOIS",            analyze_whois,         False),
}


def scan_site(url: str, names: Optional[List[str]] = None) -> dict:
    """Run the modules and return the result; "error" is set when the web
    server gave no answer."""
    names = names or list(MODULES)
    report_data: dict = {"url": url, "scanned": now_str(), "modules": names, "_scores": {}}
    page: Optional[requests.Response] = None
    for i, name in enumerate(names, 1):
        title, function, needs_page = MODULES[name]
        if len(names) > 1:
            print()
            print(c(f"  ── [{i}/{len(names)}]  {title} ──", C.GOLD))
        if name == "headers":
            page = analyze_headers(url, report_data)
        elif not needs_page:
            function(url, report_data)
        else:
            if page is None and "error" not in report_data:
                try:
                    with Spinner("Fetching page"):
                        page = fetch(url)
                except requests.RequestException as e:
                    report_data["error"] = reason_of(e)
            if page is None:
                warn(f"{title}: skipped, no answer ({report_data['error']})")
            else:
                function(page, report_data)
    if report_data["_scores"]:
        compute_final_score(report_data)
    return report_data


def print_result(report_data: dict) -> None:
    """Score of a scan; modules without points have none."""
    if not report_data["_scores"]:
        return
    print()
    if len(report_data["modules"]) > 1:
        print(c("  ╔══════════════════════════════════════════════╗", C.CYAN, C.BOLD))
        print(c("  ║", C.CYAN) + c("         FINAL SECURITY SCORE                 ", C.GOLD, C.BOLD) + c("║", C.CYAN))
        print(c("  ╚══════════════════════════════════════════════╝", C.CYAN, C.BOLD))
        print()
        row("Target",  report_data["url"])
        row("Score",   score_badge(report_data["security_score"]))
        row("Modules", str(len(report_data["modules"])))
    print_posture(report_data)


def full_scan(url: str):
    print()
    print(c(f"  ══ Full Scan: {url} ══", C.CYAN, C.BOLD))
    divider("═", C.CYAN)
    report_data = scan_site(url)
    print_result(report_data)
    print()
    prompt_output([report_data])


def run_single(name: str, url: str):
    report_data = scan_site(url, [name])
    print_result(report_data)
    if any(report_data.get(k) for k in ("headers", "ssl", "technologies", "cookies", "redirects", "ports",
                                        "robots_sitemap", "dns", "whois")):
        if _prompt_bool("Save output?", True):
            prompt_output([report_data])
    elif report_data.get("error"):
        err("Nothing to save")
