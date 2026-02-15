from typing import Annotated, List
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi import Depends, HTTPException, status, Request, Cookie
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core import security
from app.core.config import settings
from app.core.db import get_db
from app.models import TokenPayload, User, RoleEnum

SessionDep = Annotated[AsyncSession, Depends(get_db)]

async def get_current_user_token(
    request: Request,
    access_token: Annotated[str | None, Cookie()] = None
) -> TokenPayload:
    """
    Extracts token from HttpOnly Cookie. 
    Validate against Redis Blacklist (TODO: Add Redis Logic here).
    """
    if not access_token:
        # Fallback to Authorization header for testing via Swagger UI if needed
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            access_token = auth_header.split(" ")[1]
    
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    try:
        payload = jwt.decode(
            access_token, settings.SECRET_KEY, algorithms=[security.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    
    # TODO: Check Redis Blacklist: if redis.get(f"blacklist:{token_data.jti}"): raise 403
    
    return token_data

async def get_current_user(
    session: SessionDep, 
    token_data: Annotated[TokenPayload, Depends(get_current_user_token)]
) -> User:
    user = await session.get(User, token_data.sub)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]

def require_role(required_roles: List[RoleEnum]):
    """
    RBAC Dependency Factory.
    Usage: Depends(require_role([RoleEnum.ADMIN, RoleEnum.FACULTY]))
    """
    def role_checker(current_user: CurrentUser):
        if current_user.role not in required_roles and current_user.role != RoleEnum.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role {current_user.role} insufficient. Required: {required_roles}"
            )
        return current_user
    return role_checker
    
def get_current_active_superuser(current_user: CurrentUser) -> User:
    if current_user.role != RoleEnum.ADMIN:
        raise HTTPException(
            status_code=403, detail="The user doesn't have enough privileges"
        )
    return current_user
# Shortcuts
AdminUser = Annotated[User, Depends(require_role([RoleEnum.ADMIN]))]