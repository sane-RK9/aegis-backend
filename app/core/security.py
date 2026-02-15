from datetime import datetime, timedelta, timezone
from typing import Any
import uuid

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from app.core.config import settings

password_hash = PasswordHash((Argon2Hasher(),))
ALGORITHM = "HS256"

def create_token(subject: str | Any, role: str, expires_delta: timedelta, type: str = "access") -> tuple[str, str]:
    """
    Creates a JWT. Returns (token_str, jti).
    """
    expire = datetime.now(timezone.utc) + expires_delta
    jti = str(uuid.uuid4())
    to_encode = {
        "exp": expire, 
        "sub": str(subject), 
        "role": role, 
        "type": type,
        "jti": jti
    }
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt, jti

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Adapting to standard pwdlib usage:
    try:
        return password_hash.verify(plain_password, hashed_password)
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    return password_hash.hash(password)