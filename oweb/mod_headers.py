

from __future__ import annotations
from .deps import Optional, requests
from .session import make_session
from .spinner import Spinner
from .ui import C, c
from .ui_helpers import err, print_header, row, section_line

# ════════════════════════════════════════════════════════════════
#   MODULE 1: HTTP HEADERS
# ════════════════════════════════════════════════════════════════

SECURITY_HEADERS = {
    "strict-transport-security":   ("HSTS",              10, "Enforces HTTPS connections"),
    "content-security-policy":     ("CSP",               10, "Prevents XSS & injection attacks"),
    "x-frame-options":             ("X-Frame-Options",    8, "Prevents clickjacking"),
    "x-content-type-options":      ("X-Content-Type",     7, "Prevents MIME-type sniffing"),
    "referrer-policy":             ("Referrer-Policy",    5, "Controls referrer info leakage"),
    "permissions-policy":          ("Permissions-Policy", 5, "Restricts browser feature access"),
    "x-xss-protection":            ("X-XSS-Protection",   5, "Legacy XSS filter (Chrome/IE)"),
    "cross-origin-opener-policy":  ("COOP",               5, "Isolates browsing context"),
    "cross-origin-embedder-policy":("COEP",               5, "Controls cross-origin embeds"),
}

SENSITIVE_HEADERS = [
    "server", "x-powered-by", "x-aspnet-version",
    "x-aspnetmvc-version", "x-generator", "x-drupal-cache",
]

def analyze_headers(url: str, report_data: dict) -> Optional[requests.Response]:
    print_header("HTTP Headers Analysis", url)
    score_gained  = 0
    score_max     = sum(v[1] for v in SECURITY_HEADERS.values())
    header_result = {"present": [], "missing": [], "sensitive": [], "info": {}}

    try:
        sess = make_session()
        sp   = Spinner("Fetching headers")
        sp.start()
        resp = sess.get(url, timeout=12, allow_redirects=True)
        sp.stop()
        h    = {k.lower(): v for k, v in resp.headers.items()}

        section_line("General")
        sc_clr = C.LIME if resp.status_code == 200 else C.YELLOW if resp.status_code < 400 else C.CRIMSON
        row("Status Code", c(str(resp.status_code), sc_clr, C.BOLD))
        row("Final URL",   resp.url[:70])
        row("Content-Type", h.get("content-type", "N/A")[:60])
        row("Server",       h.get("server", c("(hidden)", C.GRAY)))
        row("X-Powered-By", h.get("x-powered-by", c("(hidden)", C.GRAY)))

        section_line("Sensitive Headers (Info Leakage)")
        found_sensitive = False
        for sh in SENSITIVE_HEADERS:
            if sh in h:
                found_sensitive = True
                print(f"  {c('│ ⚠ ', C.ORANGE)}{c(sh, C.YELLOW, C.BOLD)}: {c(h[sh], C.ORANGE)}")
                header_result["sensitive"].append({"header": sh, "value": h[sh]})
                header_result["info"][sh] = h[sh]
        if not found_sensitive:
            print(f"  {c('│', C.CYAN)}  {c('No sensitive headers exposed  ✔', C.LIME)}")

        section_line("Security Headers")
        for hdr_key, (name, pts, desc) in SECURITY_HEADERS.items():
            if hdr_key in h:
                score_gained += pts
                val = h[hdr_key]
                short = (val[:62] + "…") if len(val) > 63 else val
                print(f"  {c('│', C.CYAN)} {c('[✔]', C.LIME)} {c(name.ljust(26), C.WHITE, C.BOLD)} {c(short, C.DGRAY)}")
                header_result["present"].append({"header": name, "value": val, "points": pts})
            else:
                print(f"  {c('│', C.CYAN)} {c('[✘]', C.CRIMSON)} {c(name.ljust(26), C.GRAY)}  {c('Missing — ' + desc, C.DGRAY)}")
                header_result["missing"].append({"header": name, "points": pts, "description": desc})

        sec_score = round((score_gained / score_max) * 60)
        print()
        print(f"  {c('Header Security Score:', C.CYAN)}  {c(f'{sec_score}/60', C.WHITE, C.BOLD)}")

        report_data["headers"]       = header_result
        report_data["status_code"]   = resp.status_code
        report_data["final_url"]     = resp.url
        report_data["_scores"]["headers"] = sec_score
        return resp

    except requests.exceptions.SSLError:
        err("SSL certificate error — try http:// prefix")
    except requests.exceptions.ConnectionError:
        err("Connection failed — check the URL")
    except requests.exceptions.Timeout:
        err("Request timed out")
    except Exception as e:
        err(f"Header fetch failed: {e}")
    return None
