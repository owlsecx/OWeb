<h1 align="center">🦉 OWeb</h1>

<p align="center"><b>Web Recon & Security Analysis Suite</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OWeb/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

## 📌 Overview

OWeb is a terminal suite for web reconnaissance and security analysis. For a target site it inspects HTTP security headers, the SSL/TLS certificate and cipher, technologies (CMS, frameworks, analytics and WAF), cookie flags, the redirect chain, open ports, robots.txt and sitemap.xml, DNS records and WHOIS data. A full scan runs every module, calculates a security score and writes a report.

---

## ✨ Features

- Full scan: all modules plus a security score and report
- HTTP security-header analysis
- SSL/TLS certificate, trust, cipher and expiry checks, also of servers with a bad certificate
- Technology detection by the traces software leaves, not by its name in a text
- Cookie security flags and the full redirect chain
- Multi-threaded open-port scan
- robots.txt and sitemap.xml review
- DNS records (A, AAAA, MX, NS, TXT, CNAME) and WHOIS registration and expiry
- Several sites in one run, and a comparison with an earlier scan
- Reports as HTML, JSON, CSV and TXT; menu and command line

---

## ⚙️ Requirements

- **Linux**
- **Python 3.8+** with `requests`; `dnspython` is optional and gives all DNS record types

## 📥 Install

```bash
git clone https://github.com/owlsecx/OWeb.git
cd OWeb
pip install .          # installs the `OWeb` command
# or run it without installing:
python3 -m oweb
```

## 🚀 Usage

```bash
OWeb                                                    # menu
OWeb example.com -o report.html
OWeb example.com shop.example.com --modules headers,ssl,cookies
OWeb --file sites.txt --no-ports -o monday.json
OWeb --file sites.txt --no-ports --baseline monday.json -o changes.html   # exit code 3 when something changed
OWeb --compare monday.json friday.json
OWeb --help

# without installing:
python3 -m oweb --help
```

## 🗂️ Project layout

A Python package (`oweb/`): `banner`, `certificate`, `cli`, `compare`, `constants`, `deps`, `entry_point`, `full_scan`, `help`, `htmlkit`, `menu`, `mod_cookies`, `mod_dns`, `mod_headers`, `mod_ports`, `mod_redirects`, `mod_robots`, `mod_ssl`, `mod_tech`, `mod_whois`, `output`, `report`, `scoring`, `session`, `spinner`, `ui`, `ui_helpers`.

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OWeb/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
