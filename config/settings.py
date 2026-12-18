from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    base_url: str = "http://localhost:8000"
    api_base_url: str = "http://localhost:8000"
    browser: str = "chromium"
    headless: bool = True
    slow_mo_ms: int = 0
    default_timeout_ms: int = 10_000

    customer_email: str = "customer@nexora.test"
    customer_password: str = "CustomerPass123!"
    admin_email: str = "admin@nexora.test"
    admin_password: str = "AdminPass123!"

    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "nexora"
    db_user: str = "nexora"
    db_password: str = "nexora"

    storage_state_path: str = ".auth/customer.json"

    @property
    def database_url(self) -> str:
        return (
            f"host={self.db_host} port={self.db_port} dbname={self.db_name} "
            f"user={self.db_user} password={self.db_password}"
        )

    @property
    def storage_state_file(self) -> Path:
        return Path(self.storage_state_path)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
