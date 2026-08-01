from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central place for all configuration. Values are read from environment
    variables / a .env file, never hardcoded, so the same code runs the
    same way locally, in Docker, and in Azure later (Phase 11).
    """

    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: str = "http://localhost:5173"

    # All optional and empty by default — the threat intel feature checks
    # which of these are actually set and skips providers that aren't
    # configured, rather than failing. Get free-tier keys at:
    # virustotal.com, abuseipdb.com, shodan.io, otx.alienvault.com
    virustotal_api_key: str = ""
    abuseipdb_api_key: str = ""
    shodan_api_key: str = ""
    otx_api_key: str = ""

    redis_url: str = "redis://localhost:6379/0"
    threat_intel_cache_ttl_seconds: int = 86400  # 24h — free-tier API quotas are small

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
