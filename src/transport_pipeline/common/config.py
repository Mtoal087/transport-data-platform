
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # PostgreSQL
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "transport"
    postgres_user: str = "transport_user"
    postgres_password: str = ""

    # GTFS Static
    gtfs_static_url: str = (
        "https://metrostlouis.org/Transit/google_transit.zip"
    )
    gtfs_download_timeout_seconds: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
