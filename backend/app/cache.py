"""
Thin Redis wrapper used to cache threat-intel lookups
(see app/threat_intel/engine.py).

Every function here fails soft: if Redis is unreachable — not started,
wrong URL, whatever — callers get a cache miss instead of a crashed
request. Threat intel enrichment should degrade to "always live, never
cached", not take the whole feature down.
"""

import redis

from app.config import settings

_client: "redis.Redis | bool | None" = None


def _get_client():
    global _client
    if _client is None:
        try:
            client = redis.from_url(
                settings.redis_url, socket_connect_timeout=1, socket_timeout=1
            )
            client.ping()
            _client = client
        except Exception:
            _client = False  # sentinel: "tried once, unavailable" — don't retry every call
    return _client or None


def cache_get(key: str) -> str | None:
    client = _get_client()
    if client is None:
        return None
    try:
        value = client.get(key)
        return value.decode("utf-8") if value is not None else None
    except Exception:
        return None


def cache_set(key: str, value: str, ttl_seconds: int) -> None:
    client = _get_client()
    if client is None:
        return
    try:
        client.setex(key, ttl_seconds, value)
    except Exception:
        pass
