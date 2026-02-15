import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional

from pydantic import EmailStr
from sqlalchemy import DateTime, Column, Text
from sqlmodel import Field, Relationship, SQLModel

def get_datetime_utc() -> datetime:
    return datetime.now(timezone.utc)

# --- ENUMS ---
class RoleEnum(str, Enum):
    STUDENT = "student"
    FACULTY = "faculty"
    AUTHORITY = "authority"
    ADMIN = "admin"

class GrievanceStatus(str, Enum):
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"

class GrievancePriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

# --- USERS (Pillar I) ---
class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = True
    full_name: str | None = Field(default=None, max_length=255)
    role: RoleEnum = Field(default=RoleEnum.STUDENT)
    department: str | None = Field(default=None, max_length=100)
    avatar_url: str | None = Field(default=None)

class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)

class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(max_length=255)

class UserUpdate(SQLModel):
    email: EmailStr | None = None
    full_name: str | None = None
    avatar_url: str | None = None
    password: str | None = None
    is_active: bool | None = None
    role: RoleEnum | None = None

class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)
    avatar_url: str | None = Field(default=None)

class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)

class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True) # type: ignore
    )
    # Relationships
    grievances: List["Grievance"] = Relationship(back_populates="submitter")

class UserPublic(UserBase):
    id: uuid.UUID
    created_at: datetime

class UsersPublic(SQLModel):
    data: List[UserPublic]
    count: int

# --- GRIEVANCES (Pillar II) ---
class GrievanceBase(SQLModel):
    title: str = Field(min_length=5, max_length=255)
    description: str = Field(sa_column=Column(Text))
    category: str = Field(max_length=50) # Infrastructure, Academic, etc.
    priority: GrievancePriority = Field(default=GrievancePriority.MEDIUM)
    location: str | None = Field(default=None)
    is_anonymous: bool = Field(default=False)
    image_urls: List[str] = Field(default=[], sa_column=Column(Text)) # JSON or CSV storage simplified

class GrievanceCreate(GrievanceBase):
    pass

class GrievanceUpdate(SQLModel):
    status: GrievanceStatus | None = None
    remark: str | None = None # Authority remark

class Grievance(GrievanceBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    status: GrievanceStatus = Field(default=GrievanceStatus.SUBMITTED)
    created_at: datetime = Field(default_factory=get_datetime_utc, sa_type=DateTime(timezone=True)) # type: ignore
    updated_at: datetime = Field(default_factory=get_datetime_utc, sa_type=DateTime(timezone=True)) # type: ignore
    
    # Authority Feedback
    remark: str | None = Field(default=None)
    
    # Submitter Link (Nullable for Anonymous)
    submitter_id: uuid.UUID | None = Field(foreign_key="user.id", nullable=True)
    submitter: User | None = Relationship(back_populates="grievances")

class GrievancePublic(GrievanceBase):
    id: uuid.UUID
    status: GrievanceStatus
    created_at: datetime
    updated_at: datetime
    remark: str | None
    submitter_id: uuid.UUID | None # Hidden in logic if anonymous

class GrievancesPublic(SQLModel):
    data: List[GrievancePublic]
    count: int

# --- AUTH ---
class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"

class TokenPayload(SQLModel):
    sub: str | None = None
    role: RoleEnum | None = None
    jti: str | None = None # Token ID for blacklist

class Message(SQLModel):
    message: str

class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)