

from __future__ import annotations
from .deps import List, requests
from .session import fetch, reason_of
from .spinner import Spinner
from .ui import C, c, printable
from .ui_helpers import err, print_header, row, section_line

# ════════════════════════════════════════════════════════════════
#   MODULE 5: REDIRECTS
# ════════════════════════════════════════════════════════════════

def analyze_redirects(url: str, report_data: dict):
    print_header("Redirect Chain Analysis", url)
    redirect_chain: List[dict] = []

    try:
        with Spinner("Tracing redirects"):
            resp = fetch(url)

        history = resp.history + [resp]
        section_line("Chain")
        for i, r in enumerate(history):
            sc   = r.status_code
            loc  = printable(r.headers.get("Location", r.url) if r is not resp else r.url)
            clr  = C.LIME if 200 <= sc < 300 else C.YELLOW if 300 <= sc < 400 else C.CRIMSON
            arrow = "  └→ " if i > 0 else "  [IN] "
            print(f"  {c('│', C.CYAN)} {c(arrow, C.DGRAY)}{c(str(sc), clr, C.BOLD)}  {c(loc, C.WHITE)}")
            redirect_chain.append({"status": sc, "url": loc})

        https_final = resp.url.startswith("https://")
        hsts        = "strict-transport-security" in {k.lower() for k in resp.headers}

        section_line("Summary")
        row("HTTPS Final URL",  c("Yes ✔", C.LIME) if https_final else c("No ✘", C.CRIMSON))
        row("HSTS Enabled",     c("Yes ✔", C.LIME) if hsts        else c("No ✘", C.CRIMSON))
        row("Total Redirects",  str(len(resp.history)))

        report_data["redirects"] = {
            "chain": redirect_chain,
            "total": len(resp.history),
            "https_final": https_final,
            "hsts": hsts,
        }

    except requests.RequestException as e:
        err(f"Redirect trace failed: {reason_of(e)}")
