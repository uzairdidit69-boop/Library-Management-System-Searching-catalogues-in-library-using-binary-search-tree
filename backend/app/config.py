import os
from functools import lru_cache
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from pydantic_settings import BaseSettings, SettingsConfigDict


def normalize_async_db_url(raw_url: str) -> tuple[str, bool]:
    """Convert standard postgres:// or postgresql:// URLs to postgresql+asyncpg://
    and strip query parameters unsupported by asyncpg (e.g. sslmode, channel_binding).
    Returns (normalized_url, use_ssl).
    """
    if raw_url.startswith("sqlite"):
        return raw_url, False

    url = raw_url
    if url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://") :]

    parsed = urlparse(url)
    query = parse_qs(parsed.query)
    use_ssl = False

    if "sslmode" in query:
        sslmode_val = query.pop("sslmode")[0].lower()
        use_ssl = sslmode_val in ("require", "verify-ca", "verify-full")
    if "ssl" in query:
        ssl_val = query.pop("ssl")[0].lower()
        use_ssl = use_ssl or ssl_val in ("true", "1", "require")
    query.pop("channel_binding", None)

    new_query = urlencode({k: v[0] for k, v in query.items()})
    cleaned = urlunparse(parsed._replace(query=new_query))
    return cleaned, use_ssl


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "sqlite+aiosqlite:///./library.db"
    DIRECT_DATABASE_URL: str | None = None

    JWT_SECRET: str = "dev-secret-change-in-production-32chars"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 720

    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"

    MAX_BOOKS_PER_STUDENT: int = 2
    LOAN_DURATION_DAYS: int = 14
    FINE_PER_DAY: float = 1.0

    @property
    def async_database_url(self) -> tuple[str, bool]:
        url = self.DATABASE_URL
        if os.environ.get("VERCEL") and url == "sqlite+aiosqlite:///./library.db":
            url = "sqlite+aiosqlite:////tmp/library.db"
        return normalize_async_db_url(url)

    @property
    def async_direct_url(self) -> tuple[str, bool]:
        target = self.DIRECT_DATABASE_URL or self.DATABASE_URL
        return normalize_async_db_url(target)


@lru_cache
def get_settings() -> Settings:
    return Settings()
