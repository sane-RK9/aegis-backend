from typing import List, Literal
from pydantic import computed_field, AnyHttpUrl
from pydantic_core import MultiHostUrl
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str
    PROJECT_NAME: str = "AEGIS Platform"
    
    # Environment: local, staging, production
    ENVIRONMENT: Literal["local", "staging", "production"] = "local"

    # CORS & Domain Security
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []
    # Domain for cookies (e.g., .iitmandi.ac.in or None for localhost)
    DOMAIN: str | None = None 

    # Database (NeonDB / PostgreSQL)
    POSTGRES_SERVER: str
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str = ""

    # Redis (Upstash) - For Celery, WebSockets, Rate Limiting, JWT Blacklist
    REDIS_URL: str = "redis://localhost:6379/0"

    # AWS S3 (File Uploads)
    AWS_ACCESS_KEY_ID: str | None = None
    AWS_SECRET_ACCESS_KEY: str | None = None
    AWS_REGION: str = "ap-south-1"
    S3_BUCKET_NAME: str = "aegis-uploads"

    # Auth Config
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    # Institute Email Validation
    INSTITUTE_EMAIL_DOMAIN: str = "@iitmandi.ac.in"

    # Initial Superuser
    FIRST_SUPERUSER: str = "admin@iitmandi.ac.in"
    FIRST_SUPERUSER_PASSWORD: str = "admin123"

    SENTRY_DSN: str | None = None

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> MultiHostUrl:
        return str(MultiHostUrl.build(
            scheme="postgresql+asyncpg", # Explicitly Async
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        ))

    model_config = {"env_file": ".env", "extra": "ignore"}

settings = Settings()