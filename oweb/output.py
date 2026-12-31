

from __future__ import annotations
from .deps import Dict, List
from .report import REPORTS
from .session import _write_private, default_report_dir, get_domain, resolve_report_dir, safe_label
from .ui import C, c
from .ui_helpers import _prompt, err, nfo, ok, score_badge, ts_compact, warn

# ════════════════════════════════════════════════════════════════
#   OUTPUT MANAGER
# ════════════════════════════════════════════════════════════════

def prompt_output(sites: List[dict]) -> Dict[str, str]:
    url, report_data = sites[0]["url"], sites[0]
    score  = report_data.get("security_score", 0)

    print()
    print(c("  ╔══════════════════════════════════════════════════╗", C.CYAN, C.BOLD))
    print(c("  ║", C.CYAN) + c("  💾  OUTPUT MANAGER — Choose your export format  ", C.GOLD, C.BOLD) + c("  ║", C.CYAN))
    print(c("  ╚══════════════════════════════════════════════════╝", C.CYAN, C.BOLD))
    print()

    nfo(f"Target : {c(url, C.CYAN)}")
    if report_data["_scores"]:
        nfo(f"Score  : {score_badge(score)}")
    print()

    print(f"  {c('[1]', C.CYAN)}  {c('HTML ', C.WHITE, C.BOLD)}─ One page for the browser")
    print(f"  {c('[2]', C.CYAN)}  {c('JSON ', C.WHITE, C.BOLD)}─ Full data, needed for a comparison")
    print(f"  {c('[3]', C.CYAN)}  {c('CSV  ', C.WHITE, C.BOLD)}─ Flat tabular summary (spreadsheet-ready)")
    print(f"  {c('[4]', C.CYAN)}  {c('TXT  ', C.WHITE, C.BOLD)}─ Plain-text summary report")
    print(f"  {c('[5]', C.GOLD)}  {c('ALL  ', C.WHITE, C.BOLD)}─ Generate HTML + JSON + CSV + TXT")
    print(f"  {c('[6]', C.GRAY)}  {c('NONE ', C.WHITE, C.BOLD)}─ Discard — do not save anything")
    print()

    fmt_raw = _prompt("Select output format [1-6]", "1")
    fmt_map = {"1":"html","2":"json","3":"csv","4":"txt","5":"all","6":"none"}
    fmt     = fmt_map.get(fmt_raw.lower())
    if not fmt:
        err("Unknown choice — nothing saved.")
        return {}

    if fmt == "none":
        warn("Output discarded — no files saved.")
        return {}

    print()
    nfo(f"Default directory: {c(default_report_dir(), C.CYAN)}")
    out_dir = _prompt("Output directory (Enter = use default)", "")
    try:
        saved = save_report(sites, fmt, out_dir)
    except OSError as exc:
        err(f"Cannot save report: {exc}")
        return {}
    for ext, path in saved.items():
        ok(f"{ext.upper()} → {c(path, C.TEAL)}")
    return saved

def save_report(sites: List[dict], fmt: str, out_dir: str = "") -> Dict[str, str]:
    """Write the chosen formats under a name with date; raises OSError."""
    folder = resolve_report_dir(out_dir)
    prefix = f"oweb_{safe_label(get_domain(sites[0]['url']))}_{ts_compact()}"
    saved: Dict[str, str] = {}
    for kind in REPORTS if fmt == "all" else [fmt]:
        path = folder / f"{prefix}.{kind}"
        _write_private(path, REPORTS[kind](sites))
        saved[kind] = str(path)
    return saved
