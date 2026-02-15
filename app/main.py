import sentry_sdk
from contextlib import asynccontextmanager
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.api.main import api_router
from app.core.config import settings
# from app.core.db import init_db  # Helper to init async DB
# from app.core.redis import redis_client # Helper for Upstash Redis

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to Redis (Upstash) for Rate Limiting/WebSockets
    # await redis_client.ping()
    # await init_db()
    yield
    # Shutdown: Close connections
    # await redis_client.close()

if settings.SENTRY_DSN and settings.ENVIRONMENT != "local":
    sentry_sdk.init(dsn=str(settings.SENTRY_DSN), enable_tracing=True)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AEGIS - IIT Mandi",
    version="0.1.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS: Strict for Vercel domain as per Security Checklist
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_router, prefix=settings.API_V1_STR)