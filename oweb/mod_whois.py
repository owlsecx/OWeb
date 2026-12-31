from __future__ import annotations

from .deps import Dict, List, ipaddress, json, re, socket, urllib
from .constants import VERSION
from .session import get_domain
from .spinner import Spinner
from .ui import printable
from .ui_helpers import err, print_header, row


# ════════════════════════════════════════════════════════════════
#   MODULE 9: WHOIS  (asked directly at the registries)
# ════════════════════════════════════════════════════════════════


AGENT = f"OWeb/{VERSION}"

WHOIS_NOT_FOUND = re.compile(
    r"no match|not found|no data found|no entries found|no object found|domain not registered|"
    r"status:\s*(free|available)|is available for|does not exist|nothing found|tld is not supported", re.I)


def _whois_ask(server: str, query: str, timeout: float) -> str:
    with socket.create_connection((server, 43), timeout=timeout) as s:
        s.sendall((query + "\r\n").encode("idna" if query.isascii() is False else "ascii"))
        chunks: List[bytes] = []
        while True:
            chunk = s.recv(8192)
            if not chunk:
                break
            chunks.append(chunk)
    raw = b"".join(chunks)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    # control characters from a server must not reach the terminal
    return "".join(c if c.isprintable() or c in "\n\t" else " " for c in text.replace("\r", ""))


def _whois_server(tld: str, timeout: float) -> str:
    """The server IANA names for a top-level domain, "" when there is none."""
    for line in _whois_ask("whois.iana.org", tld, timeout).splitlines():
        if line.lower().startswith("whois:"):
            return line.split(":", 1)[1].strip()
    return ""


def _rdap_ask(domain: str, timeout: float, agent: str) -> dict:
    """RDAP replaces WHOIS at many registries; rdap.org knows where to ask."""
    request = urllib.request.Request(f"https://rdap.org/domain/{domain}",
                                     headers={"User-Agent": agent, "Accept": "application/rdap+json"})
    with urllib.request.urlopen(request, timeout=timeout) as reply:
        data = json.loads(reply.read().decode("utf-8", errors="replace"))
    dates = {e.get("eventAction"): e.get("eventDate", "") for e in data.get("events") or []}
    out = {"registrar": "", "created": dates.get("registration", ""), "updated": dates.get("last changed", ""),
           "expires": dates.get("expiration", ""), "status": ", ".join(data.get("status") or []),
           "nameservers": [n.get("ldhName", "").lower() for n in data.get("nameservers") or [] if n.get("ldhName")]}
    for entity in data.get("entities") or []:
        if "registrar" in (entity.get("roles") or []):
            for item in (entity.get("vcardArray") or ["", []])[1]:
                if item[0] == "fn":
                    out["registrar"] = str(item[3])
    return {k: v for k, v in out.items() if v}


def whois_lookup(domain: str, timeout: float = 10.0) -> Dict:
    """Registration data: WHOIS server of the registry, else RDAP."""
    result: Dict = {"domain": domain, "raw": "", "error": None}
    if "." not in domain:
        result["error"] = "not a domain name"
        return result
    reasons = []
    try:
        server = _whois_server(domain.rsplit(".", 1)[-1], timeout)
        if server:
            query = {"whois.denic.de": "-T dn " + domain, "whois.jprs.jp": domain + "/e"}.get(server, domain)
            raw = _whois_ask(server, query, timeout)
            result.update(server=server, raw=raw)
            _parse_whois(raw, result)
            if any(result.get(f) for f in ("registrar", "created", "expires", "status", "nameservers")):
                return result
            reasons.append(f"{server}: no such domain" if WHOIS_NOT_FOUND.search(raw) else f"{server}: no usable answer")
    except OSError as e:
        reasons.append(f"WHOIS: {e}")
    try:
        result.update(_rdap_ask(domain, timeout, AGENT), server="rdap.org")
        return result
    except urllib.error.HTTPError as e:
        reasons.append("RDAP: no such domain" if e.code == 404 else f"RDAP: HTTP {e.code}")
    except (OSError, ValueError) as e:
        reasons.append(f"RDAP: {getattr(e, 'reason', e)}")
    result["error"] = "; ".join(reasons)
    return result


def _parse_whois(raw: str, result: Dict) -> None:
    fields = {
        "registrar": ("registrar:", "registrar name:"),
        "created":   ("creation date:", "created:", "created on:", "registered on:", "registered:",
                      "registration time:", "[created on]", "domain registered:"),
        "updated":   ("updated date:", "last updated:", "last-changed:", "last-update:", "changed:",
                      "last modified:", "[last updated]", "last updated on:"),
        "expires":   ("registry expiry date:", "expir", "paid-till:", "[expires on]", "renewal date:"),
        "status":    ("domain status:", "status:", "state:", "[status]"),
    }
    lines = raw.splitlines()
    nameservers: List[str] = []
    for n, line in enumerate(lines):
        low = line.lower().strip()
        if low.startswith(("%", "#", ">>>")):
            continue
        for field, starts in fields.items():
            if field not in result and low.startswith(starts):
                value = re.split(r"[:\]]", line.strip(), maxsplit=1)[-1].strip()
                if not value and n + 1 < len(lines) and lines[n + 1].startswith((" ", "\t")):
                    value = lines[n + 1].strip()        # value on the next line (.uk, .nl)
                if value:
                    result[field] = value[:80]
        if low.startswith(("name server:", "nserver:", "[name server]")):
            value = re.split(r"[:\]]", line.strip(), maxsplit=1)[-1].split()
            if value and value[0].lower().rstrip(".") not in nameservers:
                nameservers.append(value[0].lower().rstrip("."))
    if nameservers:
        result["nameservers"] = nameservers


def registration(host: str) -> Dict:
    """Registration of the domain a host belongs to."""
    labels = host.lower().rstrip(".").encode("idna").decode("ascii").split(".")
    result: Dict = {"error": "not a domain name"}
    for i in range(max(1, len(labels) - 1)):
        result = whois_lookup(".".join(labels[i:]))
        if not result.get("error"):
            break
    return result


def analyze_whois(url: str, report_data: dict):
    domain = get_domain(url)
    print_header("WHOIS Information", domain)
    try:
        ipaddress.ip_address(domain)
        err("An address has no domain registration")
        return
    except ValueError:
        pass
    try:
        with Spinner("WHOIS lookup"):
            found = registration(domain)
    except (UnicodeError, ValueError) as e:
        found = {"error": str(e)}
    if found.get("error"):
        err(f"WHOIS: {found['error']}")
        report_data["whois_error"] = found["error"]
        return
    fields = {"Domain": found["domain"], "Registrar": found.get("registrar"), "Created": found.get("created"),
              "Expires": found.get("expires"), "Updated": found.get("updated"), "Status": found.get("status"),
              "Name Servers": ", ".join(sorted(found.get("nameservers") or []))}
    report_data["whois"] = {k: printable(v) for k, v in fields.items() if v}
    for key, val in report_data["whois"].items():
        row(key, val)
