

from __future__ import annotations
from .deps import Dict, List, requests
from .ui import C, c, printable
from .ui_helpers import nfo, print_header, section_line

# ════════════════════════════════════════════════════════════════
#   MODULE 4: COOKIES
# ════════════════════════════════════════════════════════════════

def read_cookies(resp: requests.Response) -> List[dict]:
    """Cookies of all answers on the way, read from the headers themselves:
    names of attributes are written in every spelling."""
    found: Dict[str, dict] = {}
    for answer in resp.history + [resp]:
        raw = answer.raw.headers if answer.raw is not None else {}
        for line in (raw.getlist("Set-Cookie") if hasattr(raw, "getlist") else []):
            name, *attributes = [part.strip() for part in line.split(";")]
            name, _, value = name.partition("=")
            flags = {k.strip().lower(): v.strip() for k, _, v in (x.partition("=") for x in attributes)}
            if flags.get("max-age", "1").lstrip("-") == "0" or flags.get("max-age", "").startswith("-") or not value:
                found.pop(name, None)           # the cookie is taken back
                continue
            found[name] = {"name": printable(name), "secure": "secure" in flags, "httponly": "httponly" in flags,
                           "samesite": printable(flags.get("samesite", "")).title() or "not set"}
    return list(found.values())


def analyze_cookies(resp: requests.Response, report_data: dict):
    print_header("Cookies & Security Flags", resp.url)
    cookies_data: List[dict] = []
    score     = 0
    max_score = 0

    cookies = read_cookies(resp)
    if not cookies:
        nfo("No cookies set by this server")
        report_data["cookies"]            = []
        report_data["_scores"]["cookies"] = 10
        return

    section_line(f"{len(cookies)} cookie(s) found")
    for cookie in cookies:
        max_score += 10
        c_score   = 0

        shown = cookie["name"][:30]
        secure, httponly, samesite = cookie["secure"], cookie["httponly"], cookie["samesite"]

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
        print(f"  {c('│', C.CYAN)}  {c(shown, C.CYAN, C.BOLD)}  {flag_s}")

        cookies_data.append({
            "name": cookie["name"], "secure": secure,
            "httponly": httponly, "samesite": samesite,
            "score": c_score,
        })

    cookie_score = round((score / max_score) * 20) if max_score > 0 else 0
    print()
    print(f"  {c('Cookie Security Score:', C.CYAN)}  {c(f'{cookie_score}/20', C.WHITE, C.BOLD)}")

    report_data["cookies"]            = cookies_data
    report_data["_scores"]["cookies"] = cookie_score
