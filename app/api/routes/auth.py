from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm

from app import crud
from app.api.deps import SessionDep
from app.core import security
from app.core.config import settings
from app.models import Token, UserPublic, Message  # noqa: F401

router = APIRouter(tags=["auth"])

@router.post("/login", response_model=UserPublic)
async def login(
    response: Response,
    session: SessionDep,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
) -> UserPublic:
    """
    Validates credentials, checks @iitmandi.ac.in, sets HttpOnly Cookies.
    """
    # 1. Domain Check
    if not form_data.username.endswith(settings.INSTITUTE_EMAIL_DOMAIN):
       raise HTTPException(status_code=400, detail=f"Must use {settings.INSTITUTE_EMAIL_DOMAIN} email")

    # 2. Authenticate
    user = await crud.authenticate(
        session=session, email=form_data.username, password=form_data.password
    )
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    # 3. Generate Tokens
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token, _ = security.create_token(
        user.id, role=user.role, expires_delta=access_token_expires, type="access"
    )
    
    refresh_token_expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token, _ = security.create_token(
        user.id, role=user.role, expires_delta=refresh_token_expires, type="refresh"
    )

    # 4. Set HttpOnly Cookies
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=settings.ENVIRONMENT != "local", # True in Prod
        samesite="lax", # Strict or Lax
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        domain=settings.DOMAIN
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT != "local",
        samesite="lax",
        domain=settings.DOMAIN
    )

    return user

@router.post("/logout")
async def logout(response: Response):
    """
    Clears cookies. TODO: Add JTI to Redis Blacklist.
    """
    response.delete_cookie("access_token", domain=settings.DOMAIN)
    response.delete_cookie("refresh_token", domain=settings.DOMAIN)
    return Message(message="Logged out successfully")