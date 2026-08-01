"""
AlienVault OTX — indicator general info.
Docs: https://otx.alienvault.com/api
Endpoint: GET https://otx.alienvault.com/api/v1/indicators/IPv4/{ip}/general
Auth: header "X-OTX-API-KEY"
"""

import httpx

from .base import ProviderResult

URL = "https://otx.alienvault.com/api/v1/indicators/IPv4/{ip}/general"


def _parse(data: dict) -> ProviderResult:
    pulse_info = data.get("pulse_info") or {}
    count = pulse_info.get("count", 0)
    pulses = pulse_info.get("pulses") or []
    pulse_names = [p.get("name") for p in pulses[:5] if p.get("name")]

    return ProviderResult(
        provider="otx",
        configured=True,
        summary=(
            f"Seen in {count} community threat intel pulse(s)"
            if count
            else "Not associated with any known threat intel pulses"
        ),
        malicious_score=None,  # pulse count is a signal, not a clean 0-100 score
        # OTX's "general" section is pulse/reputation-focused; full geo data
        # lives behind a separate "geo" section this client doesn't call,
        # to keep this to one request per provider per lookup.
        country=data.get("country_name"),
        asn=str(data["asn"]) if data.get("asn") else None,
        org=None,
        tags=pulse_names,
    )


def lookup_ip(ip: str, api_key: str) -> ProviderResult:
    response = httpx.get(
        URL.format(ip=ip),
        headers={"X-OTX-API-KEY": api_key},
        timeout=8.0,
    )
    response.raise_for_status()
    return _parse(response.json())
