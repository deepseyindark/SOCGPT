"""
VirusTotal API v3 — IP address report.
Docs: https://docs.virustotal.com/reference/ip-info
Endpoint: GET https://www.virustotal.com/api/v3/ip_addresses/{ip}
Auth: header "x-apikey"
"""

import httpx

from .base import ProviderResult

BASE_URL = "https://www.virustotal.com/api/v3/ip_addresses"


def _parse(data: dict) -> ProviderResult:
    """`data` is the parsed JSON body's data.attributes object. Kept as a
    pure function, separate from the HTTP call, so it can be unit tested
    against a realistic sample response without any network access."""
    stats = data.get("last_analysis_stats") or {}
    malicious = stats.get("malicious", 0)
    total = sum(stats.values()) if stats else 0
    score = round(malicious / total * 100) if total else None

    asn = data.get("asn")

    return ProviderResult(
        provider="virustotal",
        configured=True,
        summary=(
            f"{malicious}/{total} security vendors flag this IP as malicious"
            if total
            else "No vendor verdicts available for this IP yet"
        ),
        malicious_score=score,
        country=data.get("country"),
        asn=str(asn) if asn is not None else None,
        org=data.get("as_owner"),
        tags=[],
    )


def lookup_ip(ip: str, api_key: str) -> ProviderResult:
    response = httpx.get(
        f"{BASE_URL}/{ip}",
        headers={"x-apikey": api_key},
        timeout=8.0,
    )
    response.raise_for_status()
    attributes = response.json()["data"]["attributes"]
    return _parse(attributes)
