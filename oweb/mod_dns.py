

from __future__ import annotations
from .deps import HAS_DNS, _dns_resolver, socket
from .session import get_domain
from .ui import C, c
from .ui_helpers import err, nfo, print_header, row, section_line, warn

# ════════════════════════════════════════════════════════════════
#   MODULE 8: DNS RECORDS
# ════════════════════════════════════════════════════════════════

def analyze_dns(url: str, report_data: dict):
    print_header("DNS Records", url)
    domain   = get_domain(url)
    dns_data: dict = {}

    if not HAS_DNS:
        warn("dnspython not installed — using basic socket lookup only")
        warn("Install: pip install dnspython")
        try:
            ip = socket.gethostbyname(domain)
            row("A (basic)", ip)
            dns_data["A"] = [ip]
            report_data["dns"] = dns_data
        except Exception as e:
            err(f"DNS lookup failed: {e}")
        return

    record_types = ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"]
    for rtype in record_types:
        try:
            answers = _dns_resolver.resolve(domain, rtype, lifetime=5)
            vals    = []
            section_line(rtype)
            for rdata in answers:
                val = str(rdata)
                vals.append(val)
                print(f"  {c('│', C.CYAN)}  {c(val[:80], C.WHITE)}")
            dns_data[rtype] = vals
        except _dns_resolver.NXDOMAIN:
            err(f"{domain} does not exist (NXDOMAIN)"); break
        except _dns_resolver.NoAnswer:
            pass  # not all types exist — silent skip
        except Exception:
            pass

    if not dns_data:
        nfo("No DNS records found")

    report_data["dns"] = dns_data
