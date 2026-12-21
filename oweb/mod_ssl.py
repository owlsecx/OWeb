

from __future__ import annotations
from .deps import datetime, socket, ssl
from .session import get_domain
from .spinner import Spinner
from .ui import C, c
from .ui_helpers import err, nfo, ok, print_header, row, section_line, warn

# ════════════════════════════════════════════════════════════════
#   MODULE 2: SSL / TLS
# ════════════════════════════════════════════════════════════════

def analyze_ssl(url: str, report_data: dict):
    print_header("SSL / TLS Certificate", url)
    domain  = get_domain(url)
    ssl_data: dict = {}
    score   = 0

    try:
        sp = Spinner("Probing SSL")
        sp.start()
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(
            socket.create_connection((domain, 443), timeout=10),
            server_hostname=domain
        ) as s:
            cert   = s.getpeercert()
            cipher = s.cipher()
            proto  = s.version()
        sp.stop()

        subject    = dict(x[0] for x in cert.get("subject", []))
        issuer     = dict(x[0] for x in cert.get("issuer", []))
        not_after  = cert.get("notAfter", "N/A")
        not_before = cert.get("notBefore", "N/A")
        san        = [x[1] for x in cert.get("subjectAltName", [])]

        days_left = -1
        try:
            exp       = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
            days_left = (exp - datetime.utcnow()).days
            exp_str   = f"{not_after}  ({c(str(days_left) + ' days', C.LIME if days_left > 30 else C.YELLOW if days_left > 0 else C.CRIMSON)} remaining)"
            score    += 25 if days_left > 30 else 10 if days_left > 0 else 0
        except Exception:
            exp_str = not_after

        section_line("Certificate Details")
        row("Common Name",   subject.get("commonName", "N/A"))
        row("Organization",  subject.get("organizationName", "N/A"))
        row("Issuer",        issuer.get("organizationName", "N/A"))
        row("Valid From",    not_before)
        row("Valid Until",   exp_str)
        row("SANs",          (", ".join(san[:6]) + ("…" if len(san) > 6 else "")) or "None")

        section_line("Cipher & Protocol")
        c_name  = cipher[0] if cipher else "N/A"
        c_proto = cipher[1] if cipher else proto or "N/A"
        c_bits  = str(cipher[2]) if cipher else "N/A"
        row("Protocol",      c_proto)
        row("Cipher Suite",  c_name)
        row("Key Bits",      c_bits)

        # Protocol scoring
        if "TLSv1.3" in str(c_proto):
            score += 15
            ok("TLS 1.3  — Best available protocol")
        elif "TLSv1.2" in str(c_proto):
            score += 10
            nfo("TLS 1.2  — Good protocol")
        elif "TLSv1.1" in str(c_proto) or "TLSv1.0" in str(c_proto):
            warn(f"Outdated protocol: {c_proto}  — upgrade to TLS 1.3")
        else:
            err(f"Weak/unknown protocol: {c_proto}")

        print()
        print(f"  {c('SSL Score:', C.CYAN)}  {c(f'{score}/40', C.WHITE, C.BOLD)}")

        ssl_data = {
            "common_name":   subject.get("commonName", ""),
            "organization":  subject.get("organizationName", ""),
            "issuer":        issuer.get("organizationName", ""),
            "valid_from":    not_before,
            "valid_until":   not_after,
            "days_left":     days_left,
            "san":           san,
            "cipher":        c_name,
            "protocol":      str(c_proto),
            "bits":          c_bits,
        }
        report_data["ssl"]            = ssl_data
        report_data["_scores"]["ssl"] = score

    except ssl.SSLCertVerificationError as e:
        err(f"SSL Certificate Verification FAILED: {e}")
        report_data["ssl"]            = {"error": "Verification failed"}
        report_data["_scores"]["ssl"] = 0
    except ConnectionRefusedError:
        err("Port 443 closed — No SSL/TLS")
        report_data["ssl"]            = {"error": "No SSL"}
        report_data["_scores"]["ssl"] = 0
    except Exception as e:
        err(f"SSL error: {e}")
        report_data["ssl"]            = {"error": str(e)}
        report_data["_scores"]["ssl"] = 0
