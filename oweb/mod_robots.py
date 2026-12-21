

from __future__ import annotations
from .deps import urllib
from .session import get_domain, make_session
from .ui import C, c
from .ui_helpers import err, ok, print_header, warn

# ════════════════════════════════════════════════════════════════
#   MODULE 7: ROBOTS & SITEMAP
# ════════════════════════════════════════════════════════════════

def check_robots_sitemap(url: str, report_data: dict):
    print_header("Robots.txt & Sitemap", url)
    base    = f"{urllib.parse.urlparse(url).scheme}://{get_domain(url)}"
    data:   dict = {}
    sess    = make_session()

    paths = [
        ("/robots.txt",         "robots.txt"),
        ("/sitemap.xml",        "sitemap.xml"),
        ("/sitemap_index.xml",  "sitemap_index.xml"),
        ("/sitemap.txt",        "sitemap.txt"),
    ]

    for path, label in paths:
        full = base + path
        try:
            resp = sess.get(full, timeout=8)
            if resp.status_code == 200:
                lines = resp.text.strip().splitlines()[:25]
                ok(f"{label}  ({len(resp.text):,} bytes)")
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    clr = C.CRIMSON if "Disallow" in line else C.GRAY
                    print(f"  {c('│', C.DGRAY)}  {c(line, clr)}")
                extra = len(resp.text.splitlines()) - 25
                if extra > 0:
                    print(c(f"  │  … ({extra} more lines)", C.DGRAY))
                data[label] = {"found": True, "size": len(resp.text), "preview": lines}
            else:
                warn(f"{label}  →  {resp.status_code}")
                data[label] = {"found": False, "status": resp.status_code}
        except Exception as e:
            err(f"{label}  →  {e}")
            data[label] = {"found": False}

    report_data["robots_sitemap"] = data
