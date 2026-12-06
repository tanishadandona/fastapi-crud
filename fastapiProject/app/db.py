from collections.abc import AsyncGenerator
import uuid
from sqlalchemy import Column,String,Text,DateTime,ForeignKey
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine,async_sessionmaker
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase,relationship
from datetime import datetime, timezone




DATABASE_URL="sqlite+aiosqlite:///./test.db"

class Base(DeclarativeBase):
    pass

class Post(Base):
    __tablename__="posts"
    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    caption=Column(Text)
    url=Column(String,nullable=False)
    filetype=Column(String,nullable=False)
    created_at=Column(DateTime,default=lambda: datetime.now(timezone.utc))
    filename=Column(String,nullable=False)

engine=create_async_engine(DATABASE_URL,echo=True)
async_session=async_sessionmaker(engine,expire_on_commit=False)
async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
async def get_session() -> AsyncGenerator[AsyncSession,None]:
    async with async_session() as session:
        yield session