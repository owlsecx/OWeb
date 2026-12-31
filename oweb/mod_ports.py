

from __future__ import annotations
from .deps import socket, threading
from .session import get_host
from .ui import C, c
from .ui_helpers import err, nfo, print_header

# ════════════════════════════════════════════════════════════════
#   MODULE 6: OPEN PORTS
# ════════════════════════════════════════════════════════════════

PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
    443: "HTTPS", 445: "SMB", 587: "SMTP-TLS", 993: "IMAPS",
    995: "POP3S", 3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL",
    6379: "Redis", 8080: "HTTP-Alt", 8443: "HTTPS-Alt",
    8888: "Jupyter", 9200: "Elasticsearch", 27017: "MongoDB",
}

HIGH_RISK_PORTS = {21, 23, 445, 3306, 6379, 9200, 27017}
MED_RISK_PORTS  = {22, 3389, 5432, 587}

def _check_port(host: str, port: int, service: str, results: list, lock: threading.Lock, family: int):
    sock = socket.socket(family, socket.SOCK_STREAM)
    try:
        sock.settimeout(2)
        if sock.connect_ex((host, port)) == 0:
            risk = "HIGH" if port in HIGH_RISK_PORTS else "MED" if port in MED_RISK_PORTS else "LOW"
            clr  = C.CRIMSON if risk == "HIGH" else C.YELLOW if risk == "MED" else C.LIME
            with lock:
                results.append({"port": port, "service": service, "risk": risk})
                print(f"  {c('[OPEN]', C.LIME, C.BOLD)}  {c(str(port).rjust(5), C.WHITE)}/{c(service.ljust(18), C.CYAN)}  "
                      f"Risk: {c(risk, clr, C.BOLD)}")
    except OSError:
        pass
    finally:
        sock.close()

def scan_ports(url: str, report_data: dict):
    print_header("Open Port Scan", url)
    domain  = get_host(url)
    results = []
    lock    = threading.Lock()

    try:
        found = sorted(socket.getaddrinfo(domain, None, type=socket.SOCK_STREAM), key=lambda x: x[0] != socket.AF_INET)
        family, ip = found[0][0], found[0][4][0]
        nfo(f"Target: {c(domain, C.WHITE)}  →  {c(ip, C.CYAN)}  |  Scanning {len(PORTS)} ports …")
        print()
    except (OSError, UnicodeError) as e:
        err(f"Cannot resolve host: {e}"); return

    threads = []
    for port, service in PORTS.items():
        t = threading.Thread(target=_check_port, args=(ip, port, service, results, lock, family), daemon=True)
        threads.append(t)
        t.start()
    for t in threads:
        t.join()

    if not results:
        nfo("No open ports found in the scanned range")

    report_data["ports"] = sorted(results, key=lambda x: x["port"])
    print()
    nfo(f"{len(results)} open port(s) found")
