from __future__ import annotations

from .deps import datetime, socket, ssl, timezone
from .certificate import certificate_covers, read_certificate
from .session import get_host, tls_port
from .spinner import Spinner
from .ui import C, c
from .ui_helpers import err, nfo, ok, print_header, row, section_line, warn


# ════════════════════════════════════════════════════════════════
#   MODULE 2: SSL / TLS
# ════════════════════════════════════════════════════════════════


def _handshake(host: str, port: int, verify: bool):
    """(certificate, protocol, cipher); without verification also old servers."""
    ctx = ssl.create_default_context()
    if not verify:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        try:
            ctx.minimum_version = ssl.TLSVersion.TLSv1
            ctx.set_ciphers("ALL:@SECLEVEL=0")
        except (ssl.SSLError, ValueError):
            pass
    with socket.create_connection((host, port), timeout=10) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as tls:
            return read_certificate(tls.getpeercert(binary_form=True)), tls.version() or "", tls.cipher()


def tls_facts(host: str, port: int) -> dict:
    """Certificate and connection; "problem" says why it is not trusted."""
    problem = ""
    try:
        cert, proto, cipher = _handshake(host, port, True)
    except ssl.SSLError as exc:
        problem = getattr(exc, "verify_message", "") or (exc.reason or "handshake failed").replace("_", " ").lower()
        cert, proto, cipher = _handshake(host, port, False)
    return {
        "common_name":   cert["subject"].get("CN", ""),
        "organization":  cert["subject"].get("O", ""),
        "issuer":        cert["issuer"].get("O", "") or cert["issuer"].get("CN", ""),
        "valid_from":    cert["not_before"].strftime("%Y-%m-%d"),
        "valid_until":   cert["not_after"].strftime("%Y-%m-%d"),
        "days_left":     (cert["not_after"] - datetime.now(timezone.utc)).days,
        "san":           [n.split(":", 1)[1] for n in cert["san"]],
        "covers_host":   certificate_covers(host, cert),
        "key":           cert["key"],
        "signature":     cert["signature"],
        "cipher":        cipher[0] if cipher else "",
        "protocol":      proto,
        "bits":          cipher[2] if cipher else 0,
        "trusted":       not problem,
        "problem":       problem,
    }


def analyze_ssl(url: str, report_data: dict):
    host, port = get_host(url), tls_port(url)
    print_header("SSL / TLS Certificate", f"{host}:{port}")
    report_data["_scores"]["ssl"] = 0
    try:
        with Spinner("Probing SSL"):
            facts = tls_facts(host, port)
    except ConnectionRefusedError:
        err(f"Port {port} closed — No SSL/TLS")
        report_data["ssl"] = {"error": "No SSL"}
        return
    except (OSError, ValueError, IndexError) as exc:
        text = getattr(exc, "reason", None) or getattr(exc, "strerror", None) or str(exc) or "no answer"
        err(f"No SSL/TLS: {text}")
        report_data["ssl"] = {"error": str(text)}
        return

    days = facts["days_left"]
    section_line("Certificate Details")
    row("Common Name",   facts["common_name"] or "N/A")
    row("Organization",  facts["organization"] or "N/A")
    row("Issuer",        facts["issuer"] or "N/A")
    row("Valid From",    facts["valid_from"])
    row("Valid Until",   f"{facts['valid_until']}  ("
                         + c(f"{days} days", C.LIME if days > 30 else C.YELLOW if days > 0 else C.CRIMSON) + " remaining)")
    row("Key",           f"{facts['key']}, {facts['signature']}")
    row("SANs",          (", ".join(facts["san"][:6]) + ("…" if len(facts["san"]) > 6 else "")) or "None")
    if facts["problem"]:
        err(f"NOT TRUSTED: {facts['problem']}")
    else:
        ok("Trusted: issued by a known authority for this host")

    section_line("Cipher & Protocol")
    row("Protocol",      facts["protocol"])
    row("Cipher Suite",  facts["cipher"])
    row("Key Bits",      str(facts["bits"]))
    score = 25 if days > 30 else 10 if days > 0 else 0
    if facts["protocol"] == "TLSv1.3":
        score += 15
        ok("TLS 1.3  — Best available protocol")
    elif facts["protocol"] == "TLSv1.2":
        score += 10
        nfo("TLS 1.2  — Good protocol")
    else:
        warn(f"Outdated protocol: {facts['protocol']}  — upgrade to TLS 1.3")
    if not facts["trusted"]:
        score = 0           # browsers refuse this connection
    print()
    print(f"  {c('SSL Score:', C.CYAN)}  {c(f'{score}/40', C.WHITE, C.BOLD)}")
    report_data["ssl"] = facts
    report_data["_scores"]["ssl"] = score
