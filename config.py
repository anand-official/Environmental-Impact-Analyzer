from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"


class Settings(BaseSettings):
    app_env: str = Field(default="development", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    postgres_user: str = Field(default="postgres", alias="POSTGRES_USER")
    postgres_password: str = Field(default="postgres", alias="POSTGRES_PASSWORD")
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(default="env_impact", alias="POSTGRES_DB")
    airflow_db: str = Field(default="airflow", alias="AIRFLOW_DB")

    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/env_impact",
        alias="DATABASE_URL",
    )
    airflow_database_url: str = Field(
        default="postgresql+psycopg2://postgres:postgres@localhost:5432/airflow",
        alias="AIRFLOW_DATABASE_URL",
    )

    openaq_api_key: str = Field(default="", alias="OPENAQ_API_KEY")
    openaq_base_url: str = Field(default="https://api.openaq.org/v3", alias="OPENAQ_BASE_URL")
    openaq_timeout_seconds: int = Field(default=30, alias="OPENAQ_TIMEOUT_SECONDS")
    openaq_location_limit: int = Field(default=40, alias="OPENAQ_LOCATION_LIMIT")
    openaq_max_locations: int = Field(default=25, alias="OPENAQ_MAX_LOCATIONS")
    openaq_history_days: int = Field(default=14, alias="OPENAQ_HISTORY_DAYS")

    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_cache_ttl_seconds: int = Field(default=300, alias="API_CACHE_TTL_SECONDS")
    backend_api_url: str = Field(default="http://localhost:8000", alias="BACKEND_API_URL")

    airflow_admin_username: str = Field(default="admin", alias="AIRFLOW_ADMIN_USERNAME")
    airflow_admin_password: str = Field(default="admin", alias="AIRFLOW_ADMIN_PASSWORD")
    airflow_admin_email: str = Field(default="admin@example.com", alias="AIRFLOW_ADMIN_EMAIL")

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
