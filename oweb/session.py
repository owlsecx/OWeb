

from __future__ import annotations
from .deps import HTTPAdapter, Optional, Path, Retry, os, re, requests, time, urllib
from .constants import VERSION
from .ui_helpers import _prompt, err

# ════════════════════════════════════════════════════════════════
#   HTTP SESSION FACTORY
# ════════════════════════════════════════════════════════════════

BASE_HEADERS = {
    "User-Agent":      f"OWeb/{VERSION} owlsec.org",
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
}

def make_session(retries: int = 2) -> requests.Session:
    s = requests.Session()
    s.headers.update(BASE_HEADERS)
    retry = Retry(total=retries, backoff_factor=0.5,
                  status_forcelist=[502, 503, 504], raise_on_status=False)
    s.mount("https://", HTTPAdapter(max_retries=retry))
    s.mount("http://",  HTTPAdapter(max_retries=retry))
    return s

MAX_BODY = 512 * 1024


def fetch(url: str, timeout: int = 12) -> requests.Response:
    """GET with redirects. Only the first half megabyte is read. A certificate
    that is not trusted is noted in response.untrusted, the page is read all
    the same. Raises requests.RequestException."""
    session, untrusted = make_session(), ""
    try:
        resp = session.get(url, timeout=timeout, stream=True)
    except requests.exceptions.SSLError as exc:
        if "CERTIFICATE_VERIFY_FAILED" not in str(exc) and "certificate" not in str(exc).lower():
            raise
        untrusted = "certificate not trusted"
        resp = session.get(url, timeout=timeout, stream=True, verify=False)
    with resp:
        data, end = b"", time.monotonic() + timeout
        for part in resp.iter_content(65536):
            data += part
            if len(data) >= MAX_BODY or time.monotonic() > end:
                break
    resp._content, resp._content_consumed = data, True
    resp.untrusted = untrusted
    return resp


def reason_of(exc: Exception) -> str:
    """Short text for a failed request."""
    if isinstance(exc, requests.exceptions.Timeout):
        return "no answer in time"
    if isinstance(exc, requests.exceptions.SSLError):
        return "no TLS connection possible"
    if isinstance(exc, requests.exceptions.TooManyRedirects):
        return "too many redirects"
    if re.search("NameResolution|not known|No address", str(exc)):
        return "the name does not exist"
    if isinstance(exc, requests.exceptions.ConnectionError):
        return "no connection"
    return type(exc).__name__


def get_host(url: str) -> str:
    """The host as it stands in the address, with www."""
    return urllib.parse.urlsplit(url if "://" in url else "https://" + url).hostname or ""


def get_origin(url: str) -> str:
    """scheme://host:port"""
    parts = urllib.parse.urlsplit(url)
    return f"{parts.scheme}://{parts.netloc.rpartition('@')[2]}"


def tls_port(url: str) -> int:
    """Port of the TLS service: that of an https address, else 443."""
    parts = urllib.parse.urlsplit(url)
    return (parts.port or 443) if parts.scheme == "https" else 443


def normalize_url(target: str) -> str:
    target = (target or "").strip()
    if not target or any(ch in target for ch in (" ", "\n", "\t", "\\")):
        return ""
    if "://" not in target:
        head = target.split("/")[0]
        if ":" in head and not head.startswith("["):
            _host, sep, port = head.rpartition(":")
            if not sep or not _host or not port.isdigit():
                return ""
        target = "https://" + target
    try:
        parsed = urllib.parse.urlparse(target)
        good = parsed.scheme in ("http", "https") and parsed.hostname and parsed.port != 0
        (parsed.hostname or "").encode("idna")
    except (UnicodeError, ValueError):
        return ""
    return target if good else ""

def get_domain(url: str) -> str:
    """Host without www., for DNS, WHOIS and file names."""
    parsed = urllib.parse.urlparse(url if "://" in (url or "") else "https://" + (url or ""))
    host = parsed.hostname or ""
    return re.sub(r"(?i)^www\.", "", host)

def tool_home() -> Path:
    base = os.environ.get("OWEB_HOME")
    if not base:
        xdg = os.environ.get("XDG_DATA_HOME")
        if xdg:
            base = str(Path(xdg) / "oweb")
        else:
            base = str(Path.home() / ".local" / "share" / "oweb")
    return Path(base)

def default_report_dir() -> str:
    return str(tool_home() / "reports")

def _prepare_dir(path: str) -> str:
    folder = Path(os.path.expanduser(path or default_report_dir()))
    folder.mkdir(parents=True, exist_ok=True)
    home = tool_home()
    try:
        if folder == home or home in folder.parents:
            current = folder
            while True:
                os.chmod(current, 0o700)
                if current == home:
                    break
                current = current.parent
    except OSError:
        pass
    return str(folder)

def _write_private(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.chmod(path, 0o600)

def resolve_report_dir(name: str) -> Path:
    raw = (name or "").strip()
    if not raw:
        return Path(_prepare_dir(default_report_dir()))
    path = Path(os.path.expanduser(raw))
    if path.is_absolute():
        path.mkdir(parents=True, exist_ok=True)
        return path
    return Path(_prepare_dir(str(tool_home() / Path(raw).name)))

def safe_label(domain: str) -> str:
    label = re.sub(r"[^A-Za-z0-9._-]", "_", domain or "")[:80]
    return label or "target"

def get_url() -> Optional[str]:
    raw = _prompt("Enter target URL or domain (e.g. example.com)")
    if not raw:
        err("No URL entered.")
        return None
    url = normalize_url(raw)
    if not url:
        err("Invalid target")
        return None
    return url
