from __future__ import annotations

from .deps import Any, Dict, List, csv, html, io, json
from .constants import VERSION
from .htmlkit import html_chip, html_page, html_table, html_tiles
from .scoring import posture_card
from .ui_helpers import now_str


# ════════════════════════════════════════════════════════════════
#   REPORTS  (one or several sites)
# ════════════════════════════════════════════════════════════════


CREDIT = "khaled.s.haddad · owlsec.org"


def _card(site: dict) -> dict:
    return site.get("posture") or posture_card(site)


def to_json(sites: List[dict]) -> str:
    return json.dumps({"tool": "OWeb", "version": VERSION, "generated": now_str(), "sites": sites},
                      indent=2, default=str, ensure_ascii=False) + "\n"


def csv_text(rows: List[List[Any]]) -> str:
    buf = io.StringIO()
    # a spreadsheet must not run a header value as a formula
    csv.writer(buf).writerows(["'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@") else v for v in r] for r in rows)
    return buf.getvalue()


def to_csv(sites: List[dict]) -> str:
    rows: List[List[Any]] = [["site", "module", "key", "value"]]
    for site in sites:
        def add(module, key, value):
            rows.append([site["url"], module, key, value])
        for item in site.get("headers", {}).get("present", []):
            add("header_present", item["header"], str(item["value"])[:200])
        for item in site.get("headers", {}).get("missing", []):
            add("header_missing", item["header"], item["description"])
        for item in site.get("headers", {}).get("sensitive", []):
            add("header_information", item["header"], item["value"])
        for key, value in site.get("ssl", {}).items():
            add("ssl", key, " ".join(value) if isinstance(value, list) else value)
        for tech in site.get("technologies", []):
            add("technology", tech, "detected")
        for ck in site.get("cookies", []):
            add("cookie", ck["name"], f"secure={ck['secure']} httponly={ck['httponly']} samesite={ck['samesite']}")
        for port in site.get("ports", []):
            add("port", str(port["port"]), f"{port['service']} risk={port['risk']}")
        for kind, values in site.get("dns", {}).items():
            for value in values:
                add("dns", kind, value)
        for key, value in site.get("whois", {}).items():
            add("whois", key, value)
        if site.get("error"):
            add("error", "", site["error"])
        if site.get("_scores"):
            add("score", "security_score", _card(site)["score"])
            add("score", "grade", _card(site)["grade"])
    return csv_text(rows)


def to_txt(sites: List[dict]) -> str:
    lines = [f"OWeb {VERSION}  ─  Web Recon & Security Analysis Report", "=" * 70]
    for site in sites:
        card = _card(site)
        lines += [f"Date      : {site.get('scanned', '')}", f"Target    : {site['url']}"]
        if site.get("error"):
            lines.append(f"Error     : {site['error']}")
        if site.get("_scores"):
            lines += [f"Score     : {card['score']}/100", f"Grade     : {card['grade']}", f"Complete  : {card['completeness']}%"]
            lines += [f"Note      : {note}" for note in card["notes"]]
        lines.append("─" * 70)
        for title, content in _sections(site):
            lines += ["", f"[ {title} ]"] + ["  " + "  ".join(str(x) for x in line if x not in ("", None)) for line in content[1]]
        lines += ["", "=" * 70]
    return "\n".join(lines + ["owlsec.org  ·  khaled.s.haddad"]) + "\n"


def _sections(site: dict):
    """(title, (header, rows)) of everything that was found."""
    head = site.get("headers") or {}
    if head:
        yield "HTTP Security Headers", (["Header", "State", "Value or meaning"], [
            [p["header"], "present", p["value"]] for p in head["present"]] + [
            [m["header"], "missing", m["description"]] for m in head["missing"]])
        if head["sensitive"]:
            yield "Headers That Tell Too Much", (["Header", "Value"], [[s["header"], s["value"]] for s in head["sensitive"]])
    if site.get("ssl"):
        yield "SSL / TLS", (["Field", "Value"], [
            [k.replace("_", " "), ", ".join(v) if isinstance(v, list) else v] for k, v in site["ssl"].items() if v not in ("", None)])
    if site.get("technologies"):
        yield "Technologies", (["Name"], [[t] for t in site["technologies"]])
    if site.get("cookies"):
        yield "Cookies", (["Name", "Secure", "HttpOnly", "SameSite", "Points"], [
            [k["name"], "yes" if k["secure"] else "NO", "yes" if k["httponly"] else "NO", k["samesite"], f"{k['score']}/10"]
            for k in site["cookies"]])
    if site.get("redirects"):
        yield "Redirects", (["Status", "Address"], [[x["status"], x["url"]] for x in site["redirects"]["chain"]])
    if site.get("ports"):
        yield "Open Ports", (["Port", "Service", "Risk"], [[p["port"], p["service"], p["risk"]] for p in site["ports"]])
    if site.get("robots_sitemap"):
        yield "Robots & Sitemap", (["File", "Result"], [
            [k, f"{v['size']} bytes" if v["found"] else v.get("note") or v.get("error") or f"HTTP {v.get('status')}"]
            for k, v in site["robots_sitemap"].items()])
    if site.get("dns"):
        yield "DNS Records", (["Type", "Record"], [[k, x] for k, v in site["dns"].items() for x in v])
    if site.get("whois"):
        yield "WHOIS", (["Field", "Value"], [[k, v] for k, v in site["whois"].items()])


_GOOD = {"present": "good", "missing": "medium", "HIGH": "high", "MED": "medium", "LOW": "low", "NO": "high", "yes": "good"}
_GRADE = {"A": "good", "B": "good", "C": "low", "D": "medium", "F": "high"}


def _cell(value: Any):
    text = str(value)
    return (html_chip(text, _GOOD[text]), "n") if text in _GOOD else (html.escape(text), "b") if len(text) > 40 else text


def to_html(sites: List[dict]) -> str:
    def overview(site):
        card = _card(site)
        grade = html_chip(f"{card['grade']}  {card['score']}/100", _GRADE[card["grade"]]) if site.get("_scores") else "–"
        ssl = site.get("ssl") or {}
        return [(html.escape(site["url"]), "b"), (grade, "n"), site.get("error") or f"HTTP {site.get('status_code', '–')}",
                f"{ssl['days_left']} days" if "days_left" in ssl else ssl.get("error", "–"),
                str(len(site.get("ports", []))) if "ports" in site else "–", ", ".join(site.get("technologies", [])[:6])]
    if len(sites) == 1:
        site, card = sites[0], _card(sites[0])
        ssl = site.get("ssl") or {}
        body = html_tiles([
            ("Score", f"{card['score']}/100" if site.get("_scores") else "–", f"grade {card['grade']}" if site.get("_scores") else ""),
            ("Certificate", f"{ssl['days_left']} days" if "days_left" in ssl else "–", ssl.get("problem") or ssl.get("protocol", "")),
            ("Headers missing", len((site.get("headers") or {}).get("missing", [])) if site.get("headers") else "–", ""),
            ("Open ports", len(site["ports"]) if "ports" in site else "–", "")])
        title = site["url"]
    else:
        body = "<h2>Sites</h2>" + html_table(["Site", "Grade", "Answer", "Certificate", "Open ports", "Technologies"],
                                             [overview(s) for s in sites])
        title = f"{len(sites)} sites"
    for site in sites:
        content = ""
        if site.get("error"):
            content += f"<p>No answer from the web server: {html.escape(site['error'])}</p>"
        for note in _card(site)["notes"] if site.get("_scores") else []:
            content += f"<p>{html.escape(note)}</p>"
        for name, (header, rows) in _sections(site):
            content += f"<h2>{html.escape(name)}</h2>" + html_table(header, [[_cell(x) for x in line] for line in rows])
        body += content if len(sites) == 1 else f"<details><summary>{html.escape(site['url'])}</summary>{content}</details>"
    return html_page("OWeb", VERSION, CREDIT, title, [("Scanned", sites[0].get("scanned", ""))], body)


REPORTS: Dict[str, Any] = {"html": to_html, "json": to_json, "csv": to_csv, "txt": to_txt}
