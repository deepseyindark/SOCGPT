"""
AbuseIPDB API v2 — check endpoint.
Docs: https://docs.abuseipdb.com/
Endpoint: GET https://api.abuseipdb.com/api/v2/check?ipAddress={ip}&maxAgeInDays=90
Auth: header "Key"
"""

import httpx

from .base import ProviderResult

URL = "https://api.abuseipdb.com/api/v2/check"


def _parse(data: dict) -> ProviderResult:
    """`data` is the parsed JSON body's `data` object."""
    score = data.get("abuseConfidenceScore")
    reports = data.get("totalReports", 0)

    return ProviderResult(
        provider="abuseipdb",
        configured=True,
        summary=f"{score}% abuse confidence based on {reports} community report(s)",
        malicious_score=score,
        country=data.get("countryCode"),
        org=data.get("isp"),
        tags=[data["usageType"]] if data.get("usageType") else [],
    )


def lookup_ip(ip: str, api_key: str) -> ProviderResult:
    response = httpx.get(
        URL,
        headers={"Key": api_key, "Accept": "application/json"},
        params={"ipAddress": ip, "maxAgeInDays": 90},
        timeout=8.0,
    )
    response.raise_for_status()
    data = response.json()["data"]
    return _parse(data)
