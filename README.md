<h1 align="center">🦉 OWeb</h1>

<p align="center"><b>Web Recon & Security Analysis Suite</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center"><a href="https://owlsec.org"><b>owlsec.org</b></a></p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

## 📌 Overview

OWeb is an interactive terminal suite for web reconnaissance and security analysis. For a target site it inspects HTTP security headers, the SSL/TLS certificate and cipher, technologies (CMS, frameworks, analytics and WAF), cookie flags, the redirect chain, open ports, robots.txt and sitemap.xml, DNS records and WHOIS data. A full scan runs every module, calculates a security score and writes a report.

---

## ✨ Features

- Full scan: all modules plus a security score and report
- HTTP security-header analysis
- SSL/TLS certificate, cipher and expiry checks
- Technology detection: CMS, frameworks, analytics and WAF
- Cookie security flags and the full redirect chain
- Multi-threaded open-port scan
- robots.txt and sitemap.xml review
- DNS records (A, AAAA, MX, NS, TXT, CNAME) and WHOIS registration and expiry

---

## ⚙️ Requirements

- **Linux**
- **Python 3.8+** with `requests`; `dnspython` and `python-whois` are optional and only enrich the DNS and WHOIS modules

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
OWeb
OWeb --help

# without installing:
python3 -m oweb --help
```

## 🗂️ Project layout

A Python package (`oweb/`): `banner`, `constants`, `deps`, `entry_point`, `full_scan`, `help`, `html_report`, `menu`, `mod_cookies`, `mod_dns`, `mod_headers`, `mod_ports`, `mod_redirects`, `mod_robots`, `mod_ssl`, `mod_tech`, `mod_whois`, `module_runner`, `output`, `scoring`, `session`, `spinner`, `ui`, `ui_helpers`.

## 📦 Part of OwlSec Toolkit

275+ original security and privacy tools — [owlsec.org](https://owlsec.org).

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU GPL-3.0](LICENSE).
