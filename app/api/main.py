from fastapi import APIRouter

from app.api.routes import (
    auth,       # /api/v1/auth
    users,      # /api/v1/users
    grievances, # /api/v1/grievances (Pillar II)
    utils       # Health checks, etc
)

api_router = APIRouter()


api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(grievances.router, prefix="/grievances", tags=["grievances"])
api_router.include_router(utils.router, prefix="/utils", tags=["utils"])

# Future Pillars
# api_router.include_router(academics.router, prefix="/academics", tags=["academics"])
# api_router.include_router(opportunities.router, prefix="/opportunities", tags=["opportunities"])
# api_router.include_router(community.router, prefix="/community", tags=["community"])