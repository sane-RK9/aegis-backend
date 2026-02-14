# app/core/config.py
from pydantic_settings import BaseSettings
from pydantic import PostgresDsn, computed_field
from pydantic_core import MultiHostUrl
from typing import List

class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str
    PROJECT_NAME: str

    # CORS origins 
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Database Config
    POSTGRES_SERVER: str
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str = ""


    FIRST_SUPERUSER: str = "admin@example.com" 
    FIRST_SUPERUSER_PASSWORD: str = "password"
    ENVIRONMENT: str = "local"
    SENTRY_DSN: str | None = None

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return MultiHostUrl.build(
            scheme="postgresql+asyncpg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )

    model_config = {"env_file": ".env", "extra": "ignore"}

settings = Settings()