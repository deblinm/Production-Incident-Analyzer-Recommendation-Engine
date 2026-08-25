import os
from typing import AsyncGenerator
from dotenv import load_dotenv
from loguru import logger
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

load_dotenv()

db_url = os.getenv("DATABASE_URL")

# Define Base here
class Base(DeclarativeBase):
    pass

if not db_url:
    logger.critical("DATABASE_URL environment variable is missing!")
    raise ValueError("DATABASE_URL is not set in the environment.")


class Base(DeclarativeBase):
    pass

logger.info("Initializing SQLAlchemy Asynchronous Engine...")

engine = create_async_engine(db_url, echo=True)
async_engine = create_async_engine(
    db_url,
    echo=False,
    pool_size=5,
    max_overflow=10,
    connect_args={"ssl": True}
)

logger.info("Configuring AsyncSession Sessionmaker factory...")
AsyncSessionFactory = async_sessionmaker(bind=async_engine,
                                         class_=AsyncSession,
                                         expire_on_commit=False)


async def init_db() -> None:
    """
    Executes 'CREATE TABLE IF NOT EXISTS' for all models registered in Base.
    Run during application startup in lifespan.
    """
    logger.info("Checking and creating database tables if they do not exist...")
    async with async_engine.begin() as conn:
        # Enable pgvector extension in PostgreSQL
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))

        import infrastructure.models
        await conn.run_sync(Base.metadata.create_all)
    logger.success("Database tables verified/created successfully.")


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields an async database session per request
    and automatically closes it when finished.
    """
    async with AsyncSessionFactory() as session:
        yield session

