

from __future__ import annotations
from .deps import Dict, List, Tuple, requests
from .ui import C, c
from .ui_helpers import nfo, print_header, section_line

# ════════════════════════════════════════════════════════════════
#   MODULE 3: TECHNOLOGIES
# ════════════════════════════════════════════════════════════════

TECH_SIGNATURES: Dict[str, List[Tuple]] = {
    # CMS
    "WordPress":           [("header","x-powered-by","wordpress"),("body",None,"wp-content"),("body",None,"wp-includes")],
    "Joomla":              [("body",None,"/components/com_"),("body",None,"joomla")],
    "Drupal":              [("header","x-generator","drupal"),("body",None,"drupal.js")],
    "Shopify":             [("body",None,"cdn.shopify.com"),("header","x-shopify-stage",None)],
    "Wix":                 [("body",None,"wix.com"),("body",None,"_wix_")],
    "Squarespace":         [("body",None,"squarespace.com")],
    "Webflow":             [("body",None,"webflow.com")],
    "Ghost":               [("header","x-ghost-cache-status",None),("body",None,"ghost.io")],
    "Magento":             [("body",None,"mage/"),("body",None,"magento")],
    "PrestaShop":          [("body",None,"prestashop"),("header","x-prestashop-cache",None)],
    # JS Frameworks
    "React":               [("body",None,"react.development.js"),("body",None,"__REACT"),("body",None,"react-dom")],
    "Vue.js":              [("body",None,"vue.min.js"),("body",None,"__vue__"),("body",None,"vue@")],
    "Angular":             [("body",None,"ng-version"),("body",None,"angular.min.js")],
    "Next.js":             [("body",None,"__NEXT_DATA__"),("header","x-nextjs-cache",None)],
    "Nuxt.js":             [("body",None,"__nuxt"),("body",None,"_nuxt/")],
    "Svelte":              [("body",None,"svelte-"),("body",None,"__svelte")],
    "Ember.js":            [("body",None,"ember.min.js"),("body",None,"ember-application")],
    "jQuery":              [("body",None,"jquery.min.js"),("body",None,"jquery-"),("body",None,"jquery.js")],
    "Bootstrap":           [("body",None,"bootstrap.min.css"),("body",None,"bootstrap.min.js")],
    "Tailwind CSS":        [("body",None,"tailwindcss"),("body",None,"tailwind.min.css")],
    # Servers & CDN
    "Nginx":               [("header","server","nginx")],
    "Apache":              [("header","server","apache")],
    "IIS":                 [("header","server","microsoft-iis")],
    "Cloudflare":          [("header","server","cloudflare"),("header","cf-ray",None)],
    "Vercel":              [("header","x-vercel-id",None)],
    "Netlify":             [("header","x-nf-request-id",None)],
    "AWS S3 / CloudFront": [("header","server","AmazonS3"),("header","x-amz-cf-id",None)],
    "Fastly":              [("header","x-served-by","cache-"),("header","fastly-restarts",None)],
    # Analytics
    "Google Analytics":    [("body",None,"google-analytics.com"),("body",None,"gtag(")],
    "Google Tag Manager":  [("body",None,"googletagmanager.com")],
    "Facebook Pixel":      [("body",None,"connect.facebook.net"),("body",None,"fbq(")],
    "Hotjar":              [("body",None,"hotjar.com")],
    "Intercom":            [("body",None,"intercom.io")],
    "HubSpot":             [("body",None,"hubspot.com"),("body",None,"hs-scripts")],
    "Segment":             [("body",None,"segment.io"),("body",None,"analytics.js")],
    "Mixpanel":            [("body",None,"mixpanel.com")],
    # Security
    "reCAPTCHA":           [("body",None,"recaptcha")],
    "hCaptcha":            [("body",None,"hcaptcha.com")],
    "Cloudflare WAF":      [("header","cf-mitigated",None)],
    "Akamai":              [("header","x-check-cacheable",None),("header","akamai-grn",None)],
}

TECH_CATEGORIES = {
    "CMS":        ["WordPress","Joomla","Drupal","Shopify","Wix","Squarespace","Webflow","Ghost","Magento","PrestaShop"],
    "Framework":  ["React","Vue.js","Angular","Next.js","Nuxt.js","Svelte","Ember.js","jQuery","Bootstrap","Tailwind CSS"],
    "Server/CDN": ["Nginx","Apache","IIS","Cloudflare","Vercel","Netlify","AWS S3 / CloudFront","Fastly"],
    "Analytics":  ["Google Analytics","Google Tag Manager","Facebook Pixel","Hotjar","Intercom","HubSpot","Segment","Mixpanel"],
    "Security":   ["reCAPTCHA","hCaptcha","Cloudflare WAF","Akamai"],
}

def detect_technologies(resp: requests.Response, report_data: dict):
    print_header("Technology Detection", resp.url)
    detected: List[str] = []
    h    = {k.lower(): v.lower() for k, v in resp.headers.items()}
    body = resp.text[:262144].lower()

    for tech, sigs in TECH_SIGNATURES.items():
        for (loc, key, val) in sigs:
            if loc == "header":
                if key and key in h:
                    if val is None or val.lower() in h[key]:
                        detected.append(tech)
                        break
            elif loc == "body":
                if val and val.lower() in body:
                    detected.append(tech)
                    break

    # Display by category
    for cat, members in TECH_CATEGORIES.items():
        found = [t for t in detected if t in members]
        if found:
            section_line(cat)
            for t in found:
                print(f"  {c('│', C.CYAN)}  {c('[✔]', C.LIME)}  {c(t, C.WHITE)}")

    if not detected:
        nfo("No known technologies detected (fingerprints may be obscured)")

    print()
    nfo(f"{len(detected)} technologies detected")

    report_data["technologies"] = detected
