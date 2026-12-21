

from __future__ import annotations
from .deps import Dict, csv, io, json
from .constants import VERSION
from .html_report import generate_html_report
from .scoring import compute_final_score, posture_card
from .session import _write_private, default_report_dir, get_domain, resolve_report_dir, safe_label
from .ui import C, c
from .ui_helpers import _prompt, err, nfo, now_str, ok, score_badge, ts_compact, warn

# ════════════════════════════════════════════════════════════════
#   OUTPUT MANAGER
# ════════════════════════════════════════════════════════════════

def prompt_output(url: str, report_data: dict) -> Dict[str, str]:
    score  = report_data.get("security_score", 0)

    print()
    print(c("  ╔══════════════════════════════════════════════════╗", C.CYAN, C.BOLD))
    print(c("  ║", C.CYAN) + c("  💾  OUTPUT MANAGER — Choose your export format  ", C.GOLD, C.BOLD) + c("  ║", C.CYAN))
    print(c("  ╚══════════════════════════════════════════════════╝", C.CYAN, C.BOLD))
    print()

    nfo(f"Target : {c(url, C.CYAN)}")
    nfo(f"Score  : {score_badge(score)}")
    print()

    print(f"  {c('[1]', C.CYAN)}  {c('HTML ', C.WHITE, C.BOLD)}─ Interactive report with score, tables, badges")
    print(f"  {c('[2]', C.CYAN)}  {c('JSON ', C.WHITE, C.BOLD)}─ Full structured data (machine-readable)")
    print(f"  {c('[3]', C.CYAN)}  {c('CSV  ', C.WHITE, C.BOLD)}─ Flat tabular summary (spreadsheet-ready)")
    print(f"  {c('[4]', C.CYAN)}  {c('TXT  ', C.WHITE, C.BOLD)}─ Plain-text summary report")
    print(f"  {c('[5]', C.GOLD)}  {c('ALL  ', C.WHITE, C.BOLD)}─ Generate HTML + JSON + CSV + TXT")
    print(f"  {c('[6]', C.GRAY)}  {c('NONE ', C.WHITE, C.BOLD)}─ Discard — do not save anything")
    print()

    fmt_raw = _prompt("Select output format [1-6]", "1")
    fmt_map = {"1":"html","2":"json","3":"csv","4":"txt","5":"all","6":"none"}
    fmt     = fmt_map.get(fmt_raw.lower(), "html")

    if fmt == "none":
        warn("Output discarded — no files saved.")
        return {}

    print()
    nfo(f"Default directory: {c(default_report_dir(), C.CYAN)}")
    out_dir = _prompt("Output directory (Enter = use default)", "")
    try:
        saved = save_report(url, report_data, fmt, out_dir)
    except OSError as exc:
        err(f"Cannot save report: {exc}")
        return {}
    for ext, path in saved.items():
        ok(f"{ext.upper()} → {c(path, C.TEAL)}")
    return saved

def _report_text(url: str, report_data: dict, kind: str) -> str:
    domain = get_domain(url) or "target"
    card = report_data.get("posture") or posture_card(report_data)
    if kind == "html":
        return generate_html_report(url, report_data)
    if kind == "json":
        return json.dumps(report_data, indent=2, default=str, ensure_ascii=False) + "\n"
    if kind == "csv":
        buf = io.StringIO()
        rows = [["module", "key", "value"]]
        for h_item in report_data.get("headers", {}).get("present", []):
            rows.append(["header_present", h_item.get("header", ""), str(h_item.get("value", ""))[:100]])
        for h_item in report_data.get("headers", {}).get("missing", []):
            rows.append(["header_missing", h_item.get("header", ""), h_item.get("description", "")])
        ssl_info = report_data.get("ssl", {})
        if isinstance(ssl_info, dict):
            for key, value in ssl_info.items():
                rows.append(["ssl", key, str(value)[:100]])
        for tech in report_data.get("technologies", []):
            rows.append(["technology", tech, "detected"])
        for ck in report_data.get("cookies", []):
            rows.append(["cookie", ck.get("name", ""),
                         f"secure={ck.get('secure')} httponly={ck.get('httponly')} samesite={ck.get('samesite')}"])
        for port in report_data.get("ports", []):
            rows.append(["port", str(port.get("port", "")),
                         f"{port.get('service', '')} risk={port.get('risk', '')}"])
        rows.append(["score", "security_score", str(card["score"])])
        rows.append(["score", "grade", card["grade"]])
        csv.writer(buf).writerows(rows)
        return buf.getvalue()
    lines = [
        f"OWeb {VERSION}  ─  Web Recon & Security Analysis Report",
        "=" * 70,
        f"Date      : {now_str()}",
        f"Target    : {url}",
        f"Domain    : {domain}",
        f"Score     : {card['score']}/100",
        f"Grade     : {card['grade']}",
        f"Complete  : {card['completeness']}%",
        "─" * 70,
    ]
    headers = report_data.get("headers", {})
    lines += ["", "[ Security Headers ]"]
    for item in headers.get("present", []):
        lines.append(f"  [✔] {item.get('header', '')}")
    for item in headers.get("missing", []):
        lines.append(f"  [✘] {item.get('header', '')}  — {item.get('description', '')}")
    lines += ["", "[ Technologies ]"]
    for tech in report_data.get("technologies", []):
        lines.append(f"  • {tech}")
    lines += ["", "[ Open Ports ]"]
    for port in report_data.get("ports", []):
        lines.append(f"  {port.get('port')}/{port.get('service')}  Risk={port.get('risk')}")
    for note in card["notes"]:
        lines.append(f"Note      : {note}")
    lines += ["", "─" * 70, "owlsec.org  ·  khaled.s.haddad  ·  2026"]
    return "\n".join(lines) + "\n"

def save_report(url: str, report_data: dict, fmt: str, out_dir: str = "") -> Dict[str, str]:
    if fmt == "none":
        return {}
    if "posture" not in report_data:
        compute_final_score(report_data)
    folder = resolve_report_dir(out_dir)
    prefix = f"oweb_{safe_label(get_domain(url))}_{ts_compact()}"
    kinds = ["html", "json", "csv", "txt"] if fmt == "all" else [fmt]
    saved: Dict[str, str] = {}
    for kind in kinds:
        if kind not in ("html", "json", "csv", "txt"):
            continue
        path = folder / f"{prefix}.{kind}"
        _write_private(path, _report_text(url, report_data, kind))
        saved[kind] = str(path)
    return saved
