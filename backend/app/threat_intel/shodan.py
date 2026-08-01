"""
Shodan API — host lookup.
Docs: https://developer.shodan.io/api
Endpoint: GET https://api.shodan.io/shodan/host/{ip}?key={key}
Auth: query param "key" (Shodan doesn't use a header for this endpoint)
"""

import httpx

from .base import ProviderResult

URL = "https://api.shodan.io/shodan/host/{ip}"


def _parse(data: dict) -> ProviderResult:
    ports = sorted(data.get("ports") or [])
    vulns = data.get("vulns") or []
    shodan_tags = list(data.get("tags") or [])

    tags = shodan_tags + [f"port {p}" for p in ports[:10]]

    summary_parts = [f"{len(ports)} open port(s)"]
    if vulns:
        plural = "y" if len(vulns) == 1 else "ies"
        summary_parts.append(f"{len(vulns)} known vulnerabilit{plural}")

    return ProviderResult(
        provider="shodan",
        configured=True,
        summary=", ".join(summary_parts),
        malicious_score=None,  # Shodan reports exposure, not a reputation score
        country=data.get("country_name"),
        asn=data.get("asn"),
        org=data.get("org"),
        tags=tags,
    )


def lookup_ip(ip: str, api_key: str) -> ProviderResult:
    response = httpx.get(
        URL.format(ip=ip),
        params={"key": api_key},
        timeout=8.0,
    )
    response.raise_for_status()
    return _parse(response.json())
