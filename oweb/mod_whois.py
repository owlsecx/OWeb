

from __future__ import annotations
from .deps import HAS_WHOIS, _whois
from .session import get_domain
from .spinner import Spinner
from .ui_helpers import err, print_header, row, warn

# ════════════════════════════════════════════════════════════════
#   MODULE 9: WHOIS
# ════════════════════════════════════════════════════════════════

def analyze_whois(url: str, report_data: dict):
    print_header("WHOIS Information", url)
    domain = get_domain(url)

    if not HAS_WHOIS:
        warn("python-whois not installed")
        warn("Install: pip install python-whois")
        return

    try:
        sp = Spinner("WHOIS lookup")
        sp.start()
        w  = _whois.whois(domain)
        sp.stop()

        fields = {
            "Domain":      w.domain_name,
            "Registrar":   w.registrar,
            "Created":     w.creation_date,
            "Expires":     w.expiration_date,
            "Updated":     w.updated_date,
            "Status":      w.status,
            "Name Servers":w.name_servers,
            "Emails":      w.emails,
        }

        for key, val in fields.items():
            if val is None:
                continue
            if isinstance(val, list):
                val = ", ".join(str(v) for v in val[:4])
            val = str(val)[:80]
            row(key, val)

        report_data["whois"] = {k: str(v)[:200] for k, v in fields.items() if v}

    except Exception as e:
        err(f"WHOIS failed: {e}")
