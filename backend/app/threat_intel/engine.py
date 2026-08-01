"""
Combines all four threat intel providers behind one cached lookup.

Providers without an API key configured are still included in the result
(configured=False) rather than silently omitted — the frontend shows
"not configured" for those, which is more honest than pretending only 2
of 4 sources exist.
"""

import json

import httpx

from app.cache import cache_get, cache_set
from app.config import settings

from . import abuseipdb, otx, shodan, virustotal
from .base import ProviderResult

CACHE_PREFIX = "threat_intel:ip:"

# (name, module, key-getter). Storing the *module* rather than a direct
# reference to `module.lookup_ip` matters: it means lookup_ip is resolved
# fresh on every call, so patching a provider module's function (in tests,
# or hypothetically at runtime) actually takes effect.
PROVIDERS = [
    ("virustotal", virustotal, lambda: settings.virustotal_api_key),
    ("abuseipdb", abuseipdb, lambda: settings.abuseipdb_api_key),
    ("shodan", shodan, lambda: settings.shodan_api_key),
    ("otx", otx, lambda: settings.otx_api_key),
]


def enrich_ip(ip: str) -> tuple[list[ProviderResult], bool]:
    """Returns (results, cached)."""
    cache_key = f"{CACHE_PREFIX}{ip}"

    cached_raw = cache_get(cache_key)
    if cached_raw is not None:
        try:
            payload = json.loads(cached_raw)
            return [ProviderResult(**p) for p in payload], True
        except (json.JSONDecodeError, TypeError):
            pass  # unreadable cached blob — fall through to a live lookup

    results: list[ProviderResult] = []
    for name, module, get_key in PROVIDERS:
        api_key = get_key()
        if not api_key:
            results.append(ProviderResult(provider=name, configured=False))
            continue

        try:
            results.append(module.lookup_ip(ip, api_key))
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                message = "No data available for this IP"
            elif exc.response.status_code in (401, 403):
                message = "API key was rejected — check it's valid"
            elif exc.response.status_code == 429:
                message = "Rate limit hit — try again later"
            else:
                message = f"Lookup failed (HTTP {exc.response.status_code})"
            results.append(ProviderResult(provider=name, configured=True, error=message))
        except httpx.HTTPError:
            results.append(
                ProviderResult(provider=name, configured=True, error="Request timed out or failed")
            )
        except Exception:  # noqa: BLE001 — one provider's bug should never break the others
            results.append(
                ProviderResult(provider=name, configured=True, error="Unexpected error during lookup")
            )

    cache_set(
        cache_key,
        json.dumps([r.__dict__ for r in results]),
        ttl_seconds=settings.threat_intel_cache_ttl_seconds,
    )

    return results, False
