from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app import crud
from app.core.config import settings
from app.models import User, UserCreate, RoleEnum


# Async Engine
engine = create_async_engine(
    str(settings.SQLALCHEMY_DATABASE_URI),
    echo=False,
    future=True,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Async Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

async def init_db(session: AsyncSession) -> None:
    query = select(User).where(User.email == settings.FIRST_SUPERUSER)
    result = await session.exec(query)
    user = result.first()

    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            role=RoleEnum.ADMIN,
            full_name="Initial Admin"
        )
        await crud.create_user(session=session, user_create=user_in)