

#!/usr/bin/env python3
# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                              ║
# ║   ██████╗ ██╗    ██╗███████╗██████╗                                         ║
# ║  ██╔═══██╗██║    ██║██╔════╝██╔══██╗                                        ║
# ║  ██║   ██║██║ █╗ ██║█████╗  ██████╔╝                                        ║
# ║  ██║   ██║██║███╗██║██╔══╝  ██╔══██╗                                        ║
# ║  ╚██████╔╝╚███╔███╔╝███████╗██████╔╝                                        ║
# ║   ╚═════╝  ╚══╝╚══╝ ╚══════╝╚═════╝                                         ║
# ║                                                                              ║
# ║   Tool      : OWeb — Web Recon & Security Analysis Suite                    ║
# ║   Category  : OForensics / Web Security                                     ║
# ║   Version   : v1.0                                                          ║
# ║   Developer : khaled.s.haddad                                               ║
# ║   Website   : owlsec.org                                                    ║
# ║   Platform  : Debian-based Linux OS                                         ║
# ║                                                                              ║
# ║   Modules   : Headers · SSL/TLS · Technologies · Cookies · Redirects        ║
# ║               Ports · Robots · DNS · WHOIS · Security Score · HTML Report   ║
# ║                                                                              ║
# ║   Requires  : pip install requests dnspython python-whois                   ║
# ║   AUTHORISED USE ONLY — owlsec.org                                         ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import csv
import html as html_lib
import io
import json
import os
import re
import shutil
import socket
import ssl
import sys
import textwrap
import threading
import time
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
except ImportError:
    print("\033[91m[✘] Missing: pip install requests\033[0m")
    sys.exit(1)

# Optional enrichment libs — graceful degradation
try:
    import dns.resolver as _dns_resolver
    HAS_DNS = True
except ImportError:
    HAS_DNS = False
    _dns_resolver = None

try:
    import whois as _whois
    HAS_WHOIS = True
except ImportError:
    HAS_WHOIS = False
    _whois = None
