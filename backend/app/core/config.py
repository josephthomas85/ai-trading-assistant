from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    frontend_url: str = "http://localhost:3000"
    auth_secret: str = "change-me-in-production"
    access_token_ttl_minutes: int = 720
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "aita"
    postgres_user: str = "aita"
    postgres_password: str = "aita"
    timescale_host: str = "localhost"
    timescale_port: int = 5433
    timescale_db: str = "market_data"
    timescale_user: str = "aita"
    timescale_password: str = "aita"
    redis_url: str = "redis://localhost:6379/0"
    object_storage_endpoint_url: str | None = None
    object_storage_bucket: str = "aita-artifacts"
    object_storage_access_key_id: str | None = None
    object_storage_secret_access_key: str | None = None
    market_region: str = "IN"
    risk_per_trade_pct: float = 0.5
    daily_loss_limit_pct: float = 2.0

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def timescale_dsn(self) -> str:
        return (
            f"postgresql+asyncpg://{self.timescale_user}:{self.timescale_password}"
            f"@{self.timescale_host}:{self.timescale_port}/{self.timescale_db}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
