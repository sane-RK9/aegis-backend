from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine

from app import crud
from app.core.config import settings
from app.models import User, UserCreate

engine = create_async_engine(
    str(settings.SQLALCHEMY_DATABASE_URI),
    pool_size=0,       # Disable local pool
    max_overflow=-1,   # Let Neon handle overflow
    pool_recycle=300   # Refresh connection every 5 mins
)


async def init_db(session: AsyncSession) -> None:

    # Tables should be created with Alembic migrations
    # But if you don't want to use migrations, create
    # the tables un-commenting the next lines
    # from sqlmodel import SQLModel

    # This works because the models are already imported and registered from app.models
    # SQLModel.metadata.create_all(engine)

    result = await session.execute(
        select(User).where(User.email == settings.FIRST_SUPERUSER)
    )
    user: User | None = result.scalar_one_or_none()

    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            is_superuser=True,
        )
        user = crud.create_user(session=session, user_create=user_in)
