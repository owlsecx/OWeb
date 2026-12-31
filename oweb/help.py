

from __future__ import annotations
from .deps import textwrap
from .constants import VERSION
from .ui import C, c, strip_ansi, term_width

# ════════════════════════════════════════════════════════════════
#   HELP SYSTEM
# ════════════════════════════════════════════════════════════════

def show_help():
    w   = min(term_width(), 84)
    box = w - 4

    def _top():    print(c("╔" + "═" * box + "╗", C.CYAN, C.BOLD))
    def _bot():    print(c("╚" + "═" * box + "╝", C.CYAN, C.BOLD))
    def _mid():    print(c("╠" + "═" * box + "╣", C.CYAN))
    def _sep():    print(c("║", C.CYAN) + c("  " + "─" * (box - 2), C.DGRAY) + c("║", C.CYAN))
    def _blank():  print(c("║", C.CYAN) + " " * box + c("║", C.CYAN))

    def _title(text, clr=C.GOLD):
        inner = "  ◈ " + text
        pad   = box - len(strip_ansi(inner))
        print(c("║", C.CYAN) + c(inner, clr, C.BOLD) + " " * max(0, pad) + c("║", C.CYAN))

    def _text(text, indent=4, clr=C.DGRAY):
        avail   = box - indent - 2
        for line in textwrap.wrap(text, avail):
            raw = " " * indent + line
            pad = box - len(raw)
            print(c("║", C.CYAN) + " " * indent + c(line, clr) + " " * max(0, pad) + c("║", C.CYAN))

    def _kv(key, val, indent=4):
        ks  = strip_ansi(key)
        vs  = strip_ansi(val)
        kp  = 26
        gap = max(0, kp - len(ks))
        raw = " " * indent + ks + " " * gap + vs
        pad = box - len(raw)
        print(c("║", C.CYAN) + " " * indent + key + " " * gap + val + " " * max(0, pad) + c("║", C.CYAN))

    print()
    _top()
    hdr = f"  OWeb {VERSION}  ─  Web Recon & Security Analysis Help"
    pad = box - len(hdr)
    print(c("║", C.CYAN) + c(hdr, C.GOLD, C.BOLD) + " " * max(0, pad) + c("║", C.CYAN))
    _mid()
    _blank()

    # OVERVIEW
    _title("OVERVIEW", C.TEAL)
    _blank()
    _text("OWeb is a professional web reconnaissance and security analysis suite "
          "built for Debian-based forensics systems. It performs passive and "
          "active analysis on any web target: headers, SSL/TLS, technologies, "
          "cookies, open ports, DNS records, WHOIS, redirects, and more. "
          "Results are scored and exported as HTML, JSON, CSV, or TXT reports.", clr=C.WHITE)
    _blank()
    _sep()

    # MENU
    _blank()
    _title("MENU OPTIONS")
    _blank()
    opts = [
        ("[1]", "Full Scan",        "All modules + security score + HTML report"),
        ("[2]", "HTTP Headers",     "Security header analysis with scoring"),
        ("[3]", "SSL / TLS",        "Certificate details, expiry, cipher strength"),
        ("[4]", "Technologies",     "CMS, frameworks, servers, analytics, WAF"),
        ("[5]", "Cookies",          "Cookie flags: Secure, HttpOnly, SameSite"),
        ("[6]", "Redirects",        "Full redirect chain with status codes"),
        ("[7]", "Open Ports",       "Multi-threaded port scan with risk ratings"),
        ("[8]", "Robots & Sitemap", "robots.txt and sitemap.xml analysis"),
        ("[9]", "DNS Records",      "A · AAAA · MX · NS · TXT · CNAME lookup"),
        ("[W]", "WHOIS",            "Domain registration and expiry info"),
        ("[C]", "Compare Scans",    "What changed between two JSON reports"),
        ("[H]", "Help",             "This help screen"),
        ("[0]", "Exit",             "Quit OWeb"),
    ]
    for num, name, desc in opts:
        _kv(c(num, C.CYAN, C.BOLD) + "  " + c(name, C.WHITE, C.BOLD),
            c(desc, C.GRAY), indent=4)
    _blank()
    _sep()

    # SECURITY SCORE
    _blank()
    _title("SECURITY SCORE  ─  0 to 100")
    _blank()
    ratings = [
        ("80 – 100", "EXCELLENT", C.LIME),
        ("60 –  79", "GOOD",      C.CYAN),
        ("40 –  59", "FAIR",      C.YELLOW),
        ("00 –  39", "POOR",      C.CRIMSON),
    ]
    for rng, label, clr in ratings:
        _kv(c(rng, C.DGRAY), c(label, clr, C.BOLD), indent=4)
    _blank()
    _text("The posture card scores only headers (60 pts), TLS (40 pts), and cookies (20 pts), "
          "as a share of the modules that actually ran. Technology matches are listed and "
          "are not points. An incomplete scan is not graded A.", clr=C.GRAY)
    _blank()
    _sep()

    # OUTPUT
    _blank()
    _title("OUTPUT FORMATS")
    _blank()
    fmts = [
        ("HTML ", "One self-contained page for the browser"),
        ("JSON ", "Full structured data, also for a comparison"),
        ("CSV  ", "Flat tabular export for spreadsheet analysis"),
        ("TXT  ", "Plain-text summary report"),
        ("ALL  ", "Generate all four formats at once"),
        ("NONE ", "Discard — no file written"),
    ]
    for fmt, desc in fmts:
        _kv(c(fmt, C.TEAL, C.BOLD), c(desc, C.GRAY), indent=6)
    _blank()
    _text("After each scan you choose the output format and directory interactively. "
          "OWeb never silently writes files without your consent.", clr=C.DGRAY)
    _blank()
    _sep()

    # REQUIREMENTS
    _blank()
    _title("REQUIREMENTS")
    _blank()
    _kv(c("Required", C.CYAN), c("pip install requests", C.WHITE), indent=4)
    _kv(c("Optional", C.CYAN), c("pip install dnspython  (all DNS record types)", C.GRAY), indent=4)
    _blank()
    _sep()

    # TIPS
    _blank()
    _title("TIPS")
    _blank()
    tips = [
        "You can enter a domain (example.com) — HTTPS is auto-assumed.",
        "Full Scan [1] runs all modules and offers a report.",
        "Port scan uses multithreading — very fast on low-latency targets.",
        "Use JSON export and pipe to jq for flexible post-processing.",
        "Several sites, files and comparisons: OWeb --help",
        "HTML reports open directly in any browser — share with clients.",
    ]
    for i, tip in enumerate(tips, 1):
        _kv(c(f"{i:02d}.", C.GOLD), c(tip, C.GRAY), indent=4)
    _blank()

    _mid()
    footer = f"  owlsec.org  ·  khaled.s.haddad  ·  OWeb {VERSION}  ·  2026"
    pad    = box - len(footer)
    print(c("║", C.CYAN) + c(footer, C.DGRAY) + " " * max(0, pad) + c("║", C.CYAN))
    _bot()
    print()
