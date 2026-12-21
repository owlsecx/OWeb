

from __future__ import annotations
from .deps import List, requests
from .ui import C, c
from .ui_helpers import nfo, print_header, section_line

# ════════════════════════════════════════════════════════════════
#   MODULE 4: COOKIES
# ════════════════════════════════════════════════════════════════

def analyze_cookies(resp: requests.Response, report_data: dict):
    print_header("Cookies & Security Flags", resp.url)
    cookies_data: List[dict] = []
    score     = 0
    max_score = 0

    if not resp.cookies:
        nfo("No cookies set by this server")
        report_data["cookies"]            = []
        report_data["_scores"]["cookies"] = 10
        return

    section_line(f"{len(resp.cookies)} cookie(s) found")
    for cookie in resp.cookies:
        max_score += 10
        c_score   = 0

        secure   = bool(cookie.secure)
        httponly = "httponly" in str(cookie).lower() or cookie.has_nonstandard_attr("HttpOnly")
        samesite = cookie.get_nonstandard_attr("SameSite") or "None"

        flags = []
        if secure:
            c_score += 4; flags.append(c("Secure ✔", C.LIME))
        else:
            flags.append(c("!Secure ✘", C.CRIMSON))

        if httponly:
            c_score += 4; flags.append(c("HttpOnly ✔", C.LIME))
        else:
            flags.append(c("!HttpOnly ✘", C.CRIMSON))

        ss_clr = C.LIME if samesite.lower() in ("strict","lax") else C.YELLOW
        if samesite.lower() in ("strict","lax"):
            c_score += 2
        flags.append(c(f"SameSite={samesite}", ss_clr))

        score += c_score
        flag_s = "  ".join(flags)
        print(f"  {c('│', C.CYAN)}  {c(cookie.name[:30], C.CYAN, C.BOLD)}  {flag_s}")

        cookies_data.append({
            "name": cookie.name, "secure": secure,
            "httponly": httponly, "samesite": samesite,
            "score": c_score,
        })

    cookie_score = round((score / max_score) * 20) if max_score > 0 else 0
    print()
    print(f"  {c('Cookie Security Score:', C.CYAN)}  {c(f'{cookie_score}/20', C.WHITE, C.BOLD)}")

    report_data["cookies"]            = cookies_data
    report_data["_scores"]["cookies"] = cookie_score
