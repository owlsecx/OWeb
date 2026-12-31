from __future__ import annotations

from .deps import re, requests
from .session import fetch, get_origin, reason_of
from .ui import C, c, printable
from .ui_helpers import err, ok, print_header, warn


# ════════════════════════════════════════════════════════════════
#   MODULE 7: ROBOTS & SITEMAP
# ════════════════════════════════════════════════════════════════


PATHS = {
    "robots.txt":        r"(?im)^\s*(user-agent|disallow|allow|sitemap|crawl-delay)\s*:",
    "sitemap.xml":       r"(?i)<(urlset|sitemapindex)\b",
    "sitemap_index.xml": r"(?i)<(urlset|sitemapindex)\b",
    "sitemap.txt":       r"(?im)\A\s*https?://",
}


def check_robots_sitemap(url: str, report_data: dict):
    origin = get_origin(url)
    print_header("Robots.txt & Sitemap", origin)
    data: dict = {}
    for label, pattern in PATHS.items():
        try:
            resp = fetch(f"{origin}/{label}", timeout=8)
        except requests.RequestException as e:
            err(f"{label}  →  {reason_of(e)}")
            data[label] = {"found": False, "error": reason_of(e)}
            continue
        text = resp.text
        if resp.status_code != 200:
            warn(f"{label}  →  {resp.status_code}")
            data[label] = {"found": False, "status": resp.status_code}
        elif not re.search(pattern, text):
            # many sites answer every address with their start page
            warn(f"{label}  →  the site sends another page instead")
            data[label] = {"found": False, "status": 200, "note": "another page"}
        else:
            lines = [printable(x.strip()) for x in text.strip().splitlines() if x.strip()]
            ok(f"{label}  ({len(resp.content):,} bytes)")
            for line in lines[:25]:
                print(f"  {c('│', C.DGRAY)}  {c(line[:160], C.CRIMSON if 'disallow' in line.lower() else C.GRAY)}")
            if len(lines) > 25:
                print(c(f"  │  … ({len(lines) - 25} more lines)", C.DGRAY))
            data[label] = {"found": True, "size": len(resp.content), "preview": lines[:25]}
            if label == "robots.txt":
                data[label]["disallow"] = [m.strip() for m in re.findall(r"(?im)^\s*disallow\s*:\s*(\S.*)$", printable_lines(text))]
    report_data["robots_sitemap"] = data


def printable_lines(text: str) -> str:
    return "\n".join(printable(x) for x in text.splitlines())
