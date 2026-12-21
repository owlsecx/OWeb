

from __future__ import annotations
from .deps import html_lib
from .constants import VERSION
from .scoring import posture_card
from .session import get_domain
from .ui_helpers import now_str

# ════════════════════════════════════════════════════════════════
#   HTML REPORT GENERATOR
# ════════════════════════════════════════════════════════════════

def _esc(value) -> str:
    return html_lib.escape("" if value is None else str(value), quote=True)

def generate_html_report(url: str, report_data: dict) -> str:
    card        = report_data.get("posture") or posture_card(report_data)
    domain      = get_domain(url)
    score       = int(card["score"])
    grade       = card["grade"]
    stamp       = now_str()
    shown_url   = _esc(url)
    shown_domain = _esc(domain)
    score_color = "#2ecc71" if score >= 80 else "#f39c12" if score >= 40 else "#e74c3c"
    score_label = {"A": "EXCELLENT", "B": "GOOD", "C": "FAIR", "D": "WEAK"}.get(grade, "POOR")

    def badge(ok_v):
        return '<span style="color:#2ecc71;font-weight:700">✔</span>' if ok_v else '<span style="color:#e74c3c;font-weight:700">✘</span>'

    def _section(title, content):
        return f"""
        <div class="section">
            <div class="section-title">{title}</div>
            <div class="section-body">{content}</div>
        </div>"""

    def _days_style(value) -> str:
        try:
            days = int(value)
        except (TypeError, ValueError):
            days = -1
        if days > 30:
            return "color:#2ecc71"
        if days > 0:
            return "color:#f39c12"
        return "color:#e74c3c"

    # Headers
    h = report_data.get("headers", {})
    headers_html = "<table><tr><th>Header</th><th>Status</th><th>Value / Note</th></tr>"
    for p in h.get("present", []):
        try:
            points = int(p.get("points", 0))
        except (TypeError, ValueError):
            points = 0
        headers_html += (
            f"<tr><td>{_esc(p.get('header', ''))}</td>"
            f"<td><span style='color:#2ecc71'>✔ Present (+{points}pts)</span></td>"
            f"<td style='word-break:break-all'>{_esc(str(p.get('value', ''))[:100])}</td></tr>"
        )
    for m in h.get("missing", []):
        try:
            points = int(m.get("points", 0))
        except (TypeError, ValueError):
            points = 0
        headers_html += (
            f"<tr><td>{_esc(m.get('header', ''))}</td>"
            f"<td><span style='color:#e74c3c'>✘ Missing (-{points}pts)</span></td>"
            f"<td>{_esc(m.get('description', ''))}</td></tr>"
        )
    headers_html += "</table>"
    if h.get("sensitive"):
        headers_html += "<br><strong style='color:#e74c3c'>⚠ Sensitive Headers Exposed:</strong><table><tr><th>Header</th><th>Value</th></tr>"
        for s in h["sensitive"]:
            headers_html += f"<tr><td style='color:#f39c12'>{_esc(s.get('header', ''))}</td><td>{_esc(s.get('value', ''))}</td></tr>"
        headers_html += "</table>"

    # SSL
    ssl_info = report_data.get("ssl", {})
    ssl_html = "<table><tr><th>Field</th><th>Value</th></tr>"
    if isinstance(ssl_info, dict):
        for key, value in ssl_info.items():
            if str(key).startswith("_"):
                continue
            style = _days_style(value) if key == "days_left" else ""
            shown = ", ".join(str(item) for item in value) if isinstance(value, list) else value
            ssl_html += f"<tr><td>{_esc(str(key).replace('_', ' ').title())}</td><td style='{style}'>{_esc(shown)}</td></tr>"
    ssl_html += "</table>"

    # Tech
    techs     = report_data.get("technologies", [])
    tech_html = "".join(f'<span class="tech-badge">{_esc(t)}</span>' for t in techs) or "<em>None detected</em>"

    # Cookies
    cookies      = report_data.get("cookies", [])
    cookies_html = "<table><tr><th>Name</th><th>Secure</th><th>HttpOnly</th><th>SameSite</th><th>Score</th></tr>"
    for ck in cookies:
        try:
            ck_score = int(ck.get("score", 0))
        except (TypeError, ValueError):
            ck_score = 0
        cookies_html += (f"<tr><td>{_esc(ck.get('name', ''))}</td><td>{badge(ck.get('secure'))}</td>"
                         f"<td>{badge(ck.get('httponly'))}</td><td>{_esc(ck.get('samesite', ''))}</td>"
                         f"<td>{ck_score}/10</td></tr>")
    cookies_html += "</table>"
    if not cookies:
        cookies_html = "<em>No cookies set</em>"

    # Redirects
    rd_chain = report_data.get("redirects", {}).get("chain", []) if isinstance(report_data.get("redirects"), dict) else []
    rd_html  = "<table><tr><th>Status</th><th>URL</th></tr>"
    for r in rd_chain:
        try:
            sc = int(r.get("status", 0))
        except (TypeError, ValueError):
            continue
        clr  = "#2ecc71" if 200 <= sc < 300 else "#f39c12"
        rd_html += f"<tr><td style='color:{clr};font-weight:700'>{sc}</td><td style='word-break:break-all'>{_esc(r.get('url', ''))}</td></tr>"
    rd_html += "</table>"

    # Ports
    ports      = report_data.get("ports", [])
    ports_html = "<table><tr><th>Port</th><th>Service</th><th>Risk</th></tr>"
    for p in ports:
        risk = str(p.get("risk", ""))
        rc = "#e74c3c" if risk == "HIGH" else "#f39c12" if risk == "MED" else "#2ecc71"
        try:
            port_no = int(p.get("port", 0))
        except (TypeError, ValueError):
            port_no = 0
        ports_html += f"<tr><td>{port_no}</td><td>{_esc(p.get('service', ''))}</td><td style='color:{rc};font-weight:700'>{_esc(risk)}</td></tr>"
    ports_html += "</table>" if ports else "<em>No open ports found</em>"

    # Robots
    robots      = report_data.get("robots_sitemap", {})
    robots_html = "<ul>"
    if isinstance(robots, dict):
        for key, value in robots.items():
            found = bool(value.get("found", False)) if isinstance(value, dict) else False
            size = value.get("size", 0) if isinstance(value, dict) else 0
            try:
                size = int(size)
            except (TypeError, ValueError):
                size = 0
            label = f"Found ({size} bytes)" if found else "Not Found"
            robots_html += f"<li>{badge(found)} <strong>{_esc(key)}</strong> — {_esc(label)}</li>"
    robots_html += "</ul>"

    # DNS
    dns      = report_data.get("dns", {})
    dns_html = "<table><tr><th>Type</th><th>Records</th></tr>"
    if isinstance(dns, dict):
        for rtype, vals in dns.items():
            if isinstance(vals, list):
                dns_html += f"<tr><td><strong>{_esc(rtype)}</strong></td><td>{'<br>'.join(_esc(v) for v in vals)}</td></tr>"
    dns_html += "</table>" if dns else "<em>DNS data not collected</em>"

    # WHOIS, only when that module already ran
    who = report_data.get("whois") or {}
    who_html = "<table><tr><th>Field</th><th>Value</th></tr>"
    if isinstance(who, dict) and who:
        for key, value in who.items():
            who_html += f"<tr><td>{_esc(key)}</td><td>{_esc(value)}</td></tr>"
        who_html += "</table>"
    else:
        who_html = "<em>Not collected</em>"

    # Score breakdown
    scores = report_data.get("_scores", {})
    score_rows = "".join(
        f"<tr><td>{_esc(k)}</td><td>{_esc(v)}</td></tr>"
        for k, v in scores.items()
    )
    score_rows += (
        f"<tr><td>grade</td><td>{_esc(grade)}</td></tr>"
        f"<tr><td>completeness</td><td>{int(card['completeness'])}%</td></tr>"
    )
    score_breakdown_html = f"<table><tr><th>Module</th><th>Score</th></tr>{score_rows}</table>"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OWeb Report — {shown_domain}</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  :root {{
    --bg:       #0d1117;
    --bg2:      #161b22;
    --bg3:      #1c2128;
    --border:   #30363d;
    --border2:  #21262d;
    --text:     #c9d1d9;
    --muted:    #8b949e;
    --accent:   #58a6ff;
    --green:    #2ecc71;
    --yellow:   #f39c12;
    --red:      #e74c3c;
  }}
  body   {{ font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }}
  /* HEADER */
  .header {{ background: linear-gradient(135deg, #161b22 0%, #0d1117 100%); border-bottom: 1px solid var(--border); padding: 32px 48px; }}
  .header-top {{ display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 24px; }}
  .tool-name  {{ font-size: 2.2em; font-weight: 800; color: var(--accent); letter-spacing: 3px; }}
  .tool-sub   {{ color: var(--muted); font-size: 0.9em; margin-top: 6px; }}
  /* SCORE CIRCLE */
  .score-circle {{ width: 110px; height: 110px; border-radius: 50%; background: conic-gradient({score_color} {score}%, #21262d {score}%); display: flex; align-items: center; justify-content: center; box-shadow: 0 0 20px {score_color}44; }}
  .score-inner  {{ width: 86px; height: 86px; border-radius: 50%; background: #161b22; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; }}
  .score-num    {{ font-size: 1.5em; font-weight: 800; color: {score_color}; }}
  .score-lbl    {{ font-size: 0.5em; color: var(--muted); letter-spacing: 2px; }}
  /* META */
  .meta       {{ margin-top: 24px; display: flex; gap: 40px; flex-wrap: wrap; }}
  .meta-item  {{ display: flex; flex-direction: column; gap: 4px; }}
  .meta-label {{ font-size: 0.72em; color: var(--muted); text-transform: uppercase; letter-spacing: 1.5px; }}
  .meta-value {{ font-size: 0.95em; color: var(--accent); }}
  /* SCORE BAR */
  .score-bar-wrap {{ margin: 24px 48px 0; }}
  .score-bar-track {{ background: var(--bg3); border-radius: 8px; height: 8px; overflow: hidden; border: 1px solid var(--border); }}
  .score-bar-fill  {{ height: 100%; background: linear-gradient(90deg, {score_color}aa, {score_color}); border-radius: 8px; width: {score}%; transition: width 1s; }}
  .score-bar-label {{ font-size: 0.78em; color: var(--muted); margin-top: 6px; text-align: right; }}
  /* CONTENT */
  .content {{ padding: 32px 48px; max-width: 1200px; margin: 0 auto; }}
  .section {{ background: var(--bg2); border: 1px solid var(--border); border-radius: 12px; margin-bottom: 24px; overflow: hidden; }}
  .section-title {{ background: var(--bg3); padding: 14px 22px; font-weight: 700; color: var(--accent); font-size: 0.88em; letter-spacing: 1.5px; text-transform: uppercase; border-bottom: 1px solid var(--border); }}
  .section-body  {{ padding: 22px; }}
  /* TABLE */
  table  {{ width: 100%; border-collapse: collapse; font-size: 0.87em; }}
  th     {{ background: var(--bg3); padding: 10px 16px; text-align: left; color: var(--muted); font-weight: 600; text-transform: uppercase; font-size: 0.78em; letter-spacing: 0.8px; border-bottom: 1px solid var(--border); }}
  td     {{ padding: 10px 16px; border-bottom: 1px solid var(--border2); vertical-align: top; }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: var(--bg3); }}
  /* TECH BADGES */
  .tech-badge {{ display: inline-block; background: #1f3a5c; color: var(--accent); border: 1px solid #1f6feb; border-radius: 14px; padding: 4px 14px; margin: 4px; font-size: 0.82em; font-weight: 600; }}
  /* LISTS */
  ul {{ list-style: none; padding: 0; }}
  li {{ padding: 8px 0; border-bottom: 1px solid var(--border2); font-size: 0.9em; }}
  li:last-child {{ border-bottom: none; }}
  /* FOOTER */
  .footer {{ text-align: center; padding: 24px; color: var(--muted); font-size: 0.8em; border-top: 1px solid var(--border); margin-top: 24px; }}
  .footer a {{ color: var(--accent); text-decoration: none; }}
  .footer a:hover {{ text-decoration: underline; }}
  /* GRID */
  .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
  @media (max-width: 768px) {{ .grid2 {{ grid-template-columns: 1fr; }} .header, .content {{ padding: 20px; }} }}
</style>
</head>
<body>
<div class="header">
  <div class="header-top">
    <div>
      <div class="tool-name">🦉 OWeb Report</div>
      <div class="tool-sub">Web Recon & Security Analysis  ·  owlsec.org</div>
    </div>
    <div class="score-circle">
      <div class="score-inner">
        <span class="score-num">{score}</span>
        <span class="score-lbl">{score_label}</span>
      </div>
    </div>
  </div>
  <div class="meta">
    <div class="meta-item"><span class="meta-label">Target</span><span class="meta-value">{shown_url}</span></div>
    <div class="meta-item"><span class="meta-label">Domain</span><span class="meta-value">{shown_domain}</span></div>
    <div class="meta-item"><span class="meta-label">Grade</span><span class="meta-value">{grade}</span></div>
    <div class="meta-item"><span class="meta-label">Scanned</span><span class="meta-value">{stamp}</span></div>
    <div class="meta-item"><span class="meta-label">Developer</span><span class="meta-value">khaled.s.haddad</span></div>
  </div>
</div>
<div class="score-bar-wrap">
  <div class="score-bar-track"><div class="score-bar-fill"></div></div>
  <div class="score-bar-label">Security Score: {score}/100  ·  {score_label}</div>
</div>
<div class="content">
  <div class="grid2">
    {_section("🔐 HTTP Security Headers", headers_html)}
    {_section("🔒 SSL / TLS Certificate", ssl_html)}
  </div>
  {_section("⚙️ Technologies Detected", tech_html)}
  <div class="grid2">
    {_section("🍪 Cookies & Security Flags", cookies_html)}
    {_section("↪ Redirect Chain", rd_html)}
  </div>
  <div class="grid2">
    {_section("🔌 Open Ports", ports_html)}
    {_section("🌐 DNS Records", dns_html)}
  </div>
  <div class="grid2">
    {_section("🤖 Robots & Sitemap", robots_html)}
    {_section("📊 Score Breakdown", score_breakdown_html)}
  </div>
  {_section("WHOIS", who_html)}
</div>
<div class="footer">
  Generated by <a href="https://owlsec.org" target="_blank"><strong>OWeb {VERSION}</strong></a>
  &nbsp;·&nbsp; <a href="https://owlsec.org" target="_blank">owlsec.org</a>
  &nbsp;·&nbsp; khaled.s.haddad &nbsp;·&nbsp; {stamp}
</div>
</body>
</html>"""
    return html
