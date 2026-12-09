"""Heuristic URL risk analysis.

This module does not query a live threat-intelligence feed. Its score is an
indicator-based triage score, not a verified probability that a site is fraud.
"""
from urllib.parse import urlparse, unquote
import ipaddress
import re


SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly",
    "rb.gy", "ow.ly", "buff.ly", "shorturl.at", "tiny.cc",
}
HIGH_RISK_TERMS = (
    "registration-fee", "security-deposit", "processing-fee",
    "pay-to-apply", "account-verify", "free-money", "instant-money",
)
SUSPICIOUS_TERMS = (
    "verify", "urgent", "claim", "reward", "winner", "payment",
    "login-secure", "job-offer", "bonus",
)


def analyze_url(url):
    raw_url = str(url or "").strip()
    parsed = urlparse(raw_url)
    hostname = (parsed.hostname or "").lower().rstrip(".")
    domain = hostname
    score = 0
    red_flags = []
    green_flags = []

    if not hostname or parsed.scheme.lower() not in {"http", "https"}:
        return {
            "is_https": False, "domain": domain, "domain_suspicious": True,
            "risk_score": 50.0, "result": "SUSPICIOUS",
            "red_flags": ["URL could not be parsed as a valid HTTP/HTTPS website."],
            "green_flags": [],
        }

    is_https = parsed.scheme.lower() == "https"
    if not is_https:
        score += 10
        red_flags.append("Website does not use HTTPS; this alone does not prove fraud.")
    else:
        green_flags.append("Connection URL uses HTTPS; HTTPS alone does not prove legitimacy.")

    try:
        ipaddress.ip_address(hostname)
        is_ip = True
    except ValueError:
        is_ip = False
    if is_ip:
        score += 30
        red_flags.append("URL uses a raw IP address instead of a conventional domain.")

    if hostname in SHORTENERS or any(hostname.endswith("." + item) for item in SHORTENERS):
        score += 30
        red_flags.append("URL uses a URL-shortening service, so the destination is obscured.")

    if parsed.username or parsed.password:
        score += 25
        red_flags.append("URL embeds username/password information before the host.")

    # Internationalized/punycode hosts can be legitimate, but merit checking.
    if "xn--" in hostname:
        score += 10
        red_flags.append("Domain contains an internationalized/punycode label; verify the spelling carefully.")

    # Terms in host carry more weight than terms in a path or query.
    domain_terms = ("free", "verify", "secure-login", "instant-money", "bonus", "pay-to-apply")
    domain_suspicious = any(term in hostname for term in domain_terms)
    if domain_suspicious:
        score += 15
        red_flags.append("Domain name contains wording commonly used in deceptive offers.")

    decoded_url = unquote(raw_url).lower()
    found_high = [term for term in HIGH_RISK_TERMS if term in decoded_url]
    found_suspicious = [term for term in SUSPICIOUS_TERMS if term in decoded_url]
    if found_high:
        score += min(25 + 5 * (len(found_high) - 1), 35)
        red_flags.append("URL contains high-risk payment/verification wording: " + ", ".join(found_high) + ".")
    elif found_suspicious:
        score += min(5 * len(found_suspicious), 10)
        red_flags.append("URL contains terms that warrant checking: " + ", ".join(found_suspicious) + ".")

    special_count = len(re.findall(r"[@%$&=]", raw_url))
    if special_count >= 8:
        score += 5
        red_flags.append("URL has an unusually high number of encoded or special characters.")

    if len(raw_url) > 200:
        score += 5
        red_flags.append("URL is unusually long; inspect its destination and parameters.")

    if not red_flags:
        green_flags.append("No major rule-based URL indicators were detected; this is not a guarantee of safety.")

    score = float(min(score, 100))
    if score >= 60:
        result = "HIGH RISK"
    elif score >= 25:
        result = "SUSPICIOUS"
    else:
        result = "SAFE"

    return {
        "is_https": is_https,
        "domain": domain,
        "domain_suspicious": bool(domain_suspicious),
        "risk_score": round(score, 2),
        "result": result,
        "red_flags": red_flags,
        "green_flags": green_flags,
    }
