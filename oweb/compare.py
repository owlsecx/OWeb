from __future__ import annotations

from .deps import Any, Dict, List, Path, html, ipaddress, json
from .constants import VERSION
from .htmlkit import html_chip, html_page, html_search, html_table, html_tiles
from .report import CREDIT, csv_text
from .scoring import posture_card
from .ui import C, c
from .ui_helpers import now_str, ok, print_header


# ════════════════════════════════════════════════════════════════
#   COMPARISON OF TWO SCANS
# ════════════════════════════════════════════════════════════════


def load_scan(path: str) -> List[dict]:
    """Sites of a JSON report; raises ValueError with the reason."""
    try:
        doc = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
    except OSError as e:
        raise ValueError(f"cannot read {path}: {e.strerror or e}") from e
    except ValueError as e:
        raise ValueError(f"{path}: not valid JSON") from e
    sites = doc.get("sites") if isinstance(doc, dict) and doc.get("tool") == "OWeb" else None
    if not isinstance(sites, list) or not all(isinstance(s, dict) and s.get("url") for s in sites):
        raise ValueError(f"{path}: not a JSON report of OWeb 2")
    return sites


def _facts(site: dict) -> Dict[str, Dict[str, Any]]:
    """Values to compare; a module that did not run or failed is left out."""
    facts: Dict[str, Dict[str, Any]] = {}
    if site.get("_scores"):
        card = posture_card(site)
        facts["score"] = {"grade": f"{card['grade']} ({card['score']}/100)"}
    head = site.get("headers")
    if head:
        facts["header"] = {**{p["header"]: "present" for p in head["present"]}, **{m["header"]: "missing" for m in head["missing"]}}
        facts["answer"] = {"status": site.get("status_code"), "final address": site.get("final_url")}
        facts["information"] = {s["header"]: s["value"] for s in head["sensitive"]}
    ssl = site.get("ssl") or {}
    if "days_left" in ssl:
        facts["certificate"] = {"issuer": ssl["issuer"], "valid until": ssl["valid_until"], "protocol": ssl["protocol"],
                                "trust": ssl["problem"] or "trusted", "names": ", ".join(sorted(ssl["san"]))}
    if "technologies" in site:
        facts["technology"] = {t: "used" for t in site["technologies"]}
    if "cookies" in site:
        facts["cookie"] = {k["name"]: f"Secure={'yes' if k['secure'] else 'no'} HttpOnly={'yes' if k['httponly'] else 'no'} "
                                      f"SameSite={k['samesite']}" for k in site["cookies"]}
    if "ports" in site:
        facts["port"] = {str(p["port"]): p["service"] for p in site["ports"]}
    if site.get("dns"):
        facts["dns"] = {k: ", ".join(sorted(v)) for k, v in site["dns"].items() if k != "SOA"}
        for kind in site.get("dns_failed", []):
            facts["dns"][kind] = None
    if site.get("whois"):
        facts["whois"] = {k: v for k, v in site["whois"].items() if k != "Updated"}
    robots = site.get("robots_sitemap") or {}
    if "disallow" in robots.get("robots.txt", {}):
        facts["robots"] = {"disallow": ", ".join(sorted(set(robots["robots.txt"]["disallow"])))}
    return facts


def _same_networks(a: str, b: str) -> bool:
    """Large hosters answer with other addresses of the same networks each time."""
    def networks(text):
        return {ipaddress.ip_network(f"{x}/{32 if ':' in x else 16}", strict=False) for x in text.split(", ") if x}
    return bool(networks(a) & networks(b))


def compare_scans(old: List[dict], new: List[dict]) -> List[Dict[str, str]]:
    """Differences of the sites that are in both scans."""
    before, rows = {s["url"].rstrip("/"): s for s in old}, []
    for site in new:
        prev = before.get(site["url"].rstrip("/"))
        if prev is None:
            continue
        a, b = _facts(prev), _facts(site)
        if bool(prev.get("error")) != bool(site.get("error")):
            rows.append({"site": site["url"], "what": "web server", "name": "",
                         "old": prev.get("error") or "answers", "new": site.get("error") or "answers"})
        for what in a.keys() & b.keys():
            for name in a[what].keys() | b[what].keys():
                x, y = a[what].get(name, ""), b[what].get(name, "")
                if x is not None and y is not None and x != y and not (name in ("A", "AAAA") and _same_networks(x, y)):
                    rows.append({"site": site["url"], "what": what, "name": name, "old": str(x), "new": str(y)})
    order = ["web server", "score", "answer", "certificate", "header", "information", "cookie", "technology", "port",
             "robots", "dns", "whois"]
    return sorted(rows, key=lambda r: (r["site"], order.index(r["what"]), r["name"].zfill(6)))


def print_changes(rows: List[Dict[str, str]]) -> None:
    print_header("Changes Since The Earlier Scan")
    site = ""
    for r in rows:
        if r["site"] != site:
            site = r["site"]
            print(c(f"  {site}", C.GOLD, C.BOLD))
        print(f"  {c('│', C.CYAN)} {c(r['what'].ljust(12), C.TEAL)}{c(r['name'].ljust(20), C.WHITE)} "
              f"{c(r['old'] or '–', C.GRAY)} → {c(r['new'] or '–', C.YELLOW)}")
    if not rows:
        ok("No differences.")


def changes_to(kind: str, rows: List[Dict[str, str]]) -> str:
    if kind == "json":
        return json.dumps({"tool": "OWeb", "version": VERSION, "generated": now_str(), "changes": rows},
                          indent=2, ensure_ascii=False) + "\n"
    if kind == "csv":
        return csv_text([["site", "what", "name", "old", "new"]] + [list(r.values()) for r in rows])
    if kind == "html":
        body = html_tiles([("Changes", len(rows), ""), ("Sites", len({r["site"] for r in rows}), "with changes")])
        body += "<h2>Changes</h2>" + html_search("Filter…") + html_table(["Site", "What", "Name", "Old", "New"], [
            [(html.escape(r["site"]), "n"), (html_chip(r["what"]), "n"), r["name"], (html.escape(r["old"] or "–"), "b"),
             (html.escape(r["new"] or "–"), "b")] for r in rows], find=True) if rows else "<h2>No differences</h2>"
        return html_page("OWeb", VERSION, CREDIT, "comparison of two scans", [("Generated", now_str())], body)
    return "\n".join([f"OWeb {VERSION} — comparison of two scans", ""] + [
        f"{r['site']}  {r['what']:<12}{r['name']:<20} {r['old'] or '-'} -> {r['new'] or '-'}" for r in rows]
        + ([] if rows else ["No differences."])) + "\n"
