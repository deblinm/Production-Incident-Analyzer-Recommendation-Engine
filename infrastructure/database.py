import os
from dotenv import load_dotenv
from loguru import logger
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

load_dotenv()

db_url = os.getenv("DATABASE_URL")

if not db_url:
    logger.critical("DATABASE_URL environment variable is missing!")
    raise ValueError("DATABASE_URL is not set in the environment.")

logger.info("Initializing SQLAlchemy Asynchronous Engine...")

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

