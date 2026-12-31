from __future__ import annotations

from .deps import List, Path, argparse
from .compare import changes_to, compare_scans, load_scan, print_changes
from .constants import VERSION
from .full_scan import MODULES, print_result, scan_site
from .report import REPORTS
from .scoring import posture_card
from .session import normalize_url
from .ui_helpers import err, ok, print_header, row, warn


# ════════════════════════════════════════════════════════════════
#   COMMAND LINE
# ════════════════════════════════════════════════════════════════


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="OWeb", description=f"OWeb {VERSION} — Web Recon & Security Analysis Suite",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=f"""modules: {", ".join(MODULES)}

examples:
  OWeb example.com -o report.html
  OWeb example.com shop.example.com --modules headers,ssl,cookies
  OWeb --file sites.txt --no-ports -o monday.json
  OWeb --file sites.txt --no-ports --baseline monday.json -o changes.html
  OWeb --compare monday.json friday.json

Without arguments the menu opens. Scan only sites you are allowed to test.
Exit status: 0 = done, 1 = error or a site without answer, 2 = wrong use,
             3 = a comparison found changes.""")
    p.add_argument("site", nargs="*", help="address or domain")
    p.add_argument("--file", metavar="FILE", help="read sites from a text file, one per line")
    p.add_argument("--modules", metavar="A,B", help="only these modules (default: all)")
    p.add_argument("--no-ports", action="store_true", help="leave out the port scan")
    p.add_argument("--baseline", metavar="OLD.json", help="scan, then show what changed since a saved scan")
    p.add_argument("--compare", nargs=2, metavar=("OLD.json", "NEW.json"), help="compare two saved scans")
    p.add_argument("-o", "--output", metavar="FILE", help="save as .html .json .csv or .txt")
    p.add_argument("--manual", action="store_true", help="show the reference page of the menu")
    p.add_argument("--version", "-V", action="version", version=f"OWeb {VERSION}")
    return p


def _read_sites(args) -> List[str]:
    """Addresses of the command line and of --file; raises ValueError."""
    words = list(args.site)
    if args.file:
        try:
            text = Path(args.file).expanduser().read_text(encoding="utf-8-sig", errors="replace")
        except OSError as e:
            raise ValueError(f"cannot read {args.file}: {e.strerror or e}") from e
        words += [line.split("#")[0].split()[0] for line in text.splitlines() if line.split("#")[0].split()]
    sites = []
    for word in words:
        url = normalize_url(word)
        if url:
            sites.append(url)
        else:
            warn(f"skipped, no address: {word}")
    if not sites:
        raise ValueError("no site given")
    return list(dict.fromkeys(sites))


def _save(path: str, text: str) -> bool:
    target = Path(path).expanduser()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    except OSError as e:
        err(f"Not saved: {e}")
        return False
    ok(f"Saved → {target}")
    return True


def run_cli(args, parser) -> int:
    kind = Path(args.output).suffix.lower()[1:] if args.output else ""
    if args.output and kind not in REPORTS:
        parser.error("--output needs a name ending in .html, .json, .csv or .txt")
    names = [n.strip().lower() for n in args.modules.split(",") if n.strip()] if args.modules else list(MODULES)
    unknown = [n for n in names if n not in MODULES]
    if unknown or not names:
        parser.error(f"--modules: {', '.join(MODULES)}")
    names = [n for n in MODULES if n in names and not (n == "ports" and args.no_ports)]

    def finish(old, new) -> int:
        rows = compare_scans(old, new)
        print_changes(rows)
        if args.output and not _save(args.output, changes_to(kind, rows)):
            return 1
        return 3 if rows else 0

    try:
        if args.compare:
            return finish(load_scan(args.compare[0]), load_scan(args.compare[1]))
        if not args.site and not args.file:
            parser.error("give a site, --file or --compare")
        baseline = load_scan(args.baseline) if args.baseline else None
        sites = _read_sites(args)
    except ValueError as e:
        err(str(e))
        return 1
    results = []
    for url in sites:
        results.append(scan_site(url, names))
        print_result(results[-1])
    if len(results) > 1:
        print_header("All Sites")
        for site in results:
            card = posture_card(site)
            row(site["url"], f"{card['grade']}  {card['score']}/100" if site["_scores"] else site.get("error") or "done", kw=44)
    if baseline:
        return finish(baseline, results)
    if args.output and not _save(args.output, REPORTS[kind](results)):
        return 1
    return 1 if any(site.get("error") for site in results) else 0
