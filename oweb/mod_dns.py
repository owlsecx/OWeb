

from __future__ import annotations
from .deps import HAS_DNS, _dns_exception, _dns_resolver, socket
from .session import get_domain
from .ui import C, c, printable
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
        except (OSError, UnicodeError) as e:
            err(f"DNS lookup failed: {e}")
        return

    failed = []
    for rtype in ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"]:
        try:
            vals = sorted(printable(rdata) for rdata in _dns_resolver.resolve(domain, rtype, lifetime=5))
        except _dns_resolver.NXDOMAIN:
            err(f"{domain} does not exist (NXDOMAIN)")
            break
        except _dns_resolver.NoAnswer:
            continue        # not all types exist
        except _dns_exception.DNSException as exc:
            failed.append(rtype)
            warn(f"{rtype}: no answer ({type(exc).__name__})")
            continue
        section_line(rtype)
        for val in vals:
            print(f"  {c('│', C.CYAN)}  {c(val, C.WHITE)}")
        dns_data[rtype] = vals
    if not dns_data and not failed:
        nfo("No DNS records found")
    report_data["dns"] = dns_data
    if failed:
        report_data["dns_failed"] = failed
