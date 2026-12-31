from __future__ import annotations

import argparse
import atexit
import csv
import html
import io
import ipaddress
import json
import os
import re
import signal
import socket
import ssl
import sys
import textwrap
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    from urllib3.exceptions import InsecureRequestWarning
    requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
except ImportError:
    print("OWeb needs the package requests: pip install requests", file=sys.stderr)
    sys.exit(1)

# Optional enrichment libs — graceful degradation
try:
    import dns.exception as _dns_exception
    import dns.resolver as _dns_resolver
    HAS_DNS = True
except ImportError:
    HAS_DNS = False
    _dns_resolver = _dns_exception = None
