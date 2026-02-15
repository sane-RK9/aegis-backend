import uuid
from typing import Any, Optional

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession 

from app.core.security import get_password_hash, verify_password
from app.models import User, UserCreate, UserUpdate, Grievance, GrievanceCreate, RoleEnum

# --- User CRUD ---
async def get_user_by_email(*, session: AsyncSession, email: str) -> User | None:
    statement = select(User).where(User.email == email)
    result = await session.exec(statement)
    return result.first()

async def create_user(*, session: AsyncSession, user_create: UserCreate) -> User:
    db_obj = User.model_validate(
        user_create, 
        update={"hashed_password": get_password_hash(user_create.password)}
    )
    session.add(db_obj)
    await session.commit()
    await session.refresh(db_obj)
    return db_obj

async def update_user(*, session: AsyncSession, db_user: User, user_in: UserUpdate) -> User:
    user_data = user_in.model_dump(exclude_unset=True)
    extra_data = {}
    if "password" in user_data:
        password = user_data["password"]
        hashed_password = get_password_hash(password)
        extra_data["hashed_password"] = hashed_password
    
    db_user.sqlmodel_update(user_data, update=extra_data)
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    return db_user

async def authenticate(*, session: AsyncSession, email: str, password: str) -> User | None:
    db_user = await get_user_by_email(session=session, email=email)
    if not db_user:
        # Dummy verification to prevent timing attacks
        verify_password(password, "dummy_hash") 
        return None
    if not verify_password(password, db_user.hashed_password):
        return None
    return db_user

# --- Pillar II: Grievance CRUD ---
async def create_grievance(*, session: AsyncSession, grievance_in: GrievanceCreate, submitter_id: uuid.UUID | None) -> Grievance:
    # Logic: if anonymous, submitter_id might be None or hashed (as per PDF)
    db_grievance = Grievance.model_validate(
        grievance_in, 
        update={"submitter_id": submitter_id}
    )
    session.add(db_grievance)
    await session.commit()
    await session.refresh(db_grievance)
    return db_grievance

async def get_grievances(*, session: AsyncSession, skip: int = 0, limit: int = 100) -> list[Grievance]:
    statement = select(Grievance).offset(skip).limit(limit).order_by(Grievance.created_at.desc())
    result = await session.exec(statement)
    return result.all()