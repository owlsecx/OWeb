

from __future__ import annotations
from .deps import Optional, requests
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
from .session import make_session
from .spinner import Spinner
from .ui_helpers import _prompt_bool, err

# ════════════════════════════════════════════════════════════════
#   INDIVIDUAL MODULE RUNNER
# ════════════════════════════════════════════════════════════════

def run_single(choice: str, url: str):
    report_data: dict = {"_scores": {}}
    resp: Optional[requests.Response] = None

    if choice in ("3", "4", "5"):
        try:
            sp   = Spinner("Fetching page")
            sp.start()
            sess = make_session()
            resp = sess.get(url, timeout=12, allow_redirects=True)
            sp.stop()
        except Exception as e:
            err(f"Fetch failed: {e}"); return

    dispatch = {
        "2": lambda: analyze_headers(url, report_data),
        "3": lambda: analyze_ssl(url, report_data),
        "4": lambda: detect_technologies(resp, report_data),
        "5": lambda: analyze_cookies(resp, report_data),
        "6": lambda: analyze_redirects(url, report_data),
        "7": lambda: scan_ports(url, report_data),
        "8": lambda: check_robots_sitemap(url, report_data),
        "9": lambda: analyze_dns(url, report_data),
        "W": lambda: analyze_whois(url, report_data),
    }

    fn = dispatch.get(choice)
    if fn:
        fn()

    if any(report_data.get(k) for k in ("headers","ssl","technologies","cookies","redirects","ports","robots_sitemap","dns","whois")):
        compute_final_score(report_data)
        print_posture(report_data)
        if _prompt_bool("Save output?", True):
            prompt_output(url, report_data)
