from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    amadeus_api_key: str | None = None
    amadeus_secret: str | None = None
    kiwi_api_key: str | None = None
    skyscanner_api_key: str | None = None

    postgres_db: str = "flights"
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_host: str = "postgres"
    postgres_port: int = 5432

    redis_url: str = "redis://redis:6379/0"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()

