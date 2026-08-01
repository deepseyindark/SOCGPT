"""Shared result type every threat intel provider client produces."""

from dataclasses import dataclass, field


@dataclass
class ProviderResult:
    provider: str
    configured: bool
    summary: str | None = None
    # 0-100, only populated where the provider has a clean numeric analog
    # (VirusTotal's vendor-flagged %, AbuseIPDB's abuse confidence score).
    # Shodan and OTX don't have one — their value is contextual, not scored.
    malicious_score: int | None = None
    country: str | None = None
    asn: str | None = None
    org: str | None = None
    tags: list[str] = field(default_factory=list)
    error: str | None = None
