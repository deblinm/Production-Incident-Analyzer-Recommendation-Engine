from fastapi import FastAPI,HTTPException, Depends
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager

from core.schemas import HistoricalIncident,ActiveIncident,IncidentSeverity,RecommendedMitigation
from core.matcher import KeywordIncidentMatcher
from core.llm import  OpenAILLMClient

from infrastructure.database import AsyncSessionFactory, async_engine
from infrastructure.models import ActiveIncidentTable, HistoricalIncidentTable, Base
from infrastructure.repository import PostgresIncidentRepository


# 1. Define the Lifespan (Startup/Shutdown setup)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Everything BEFORE 'yield' runs when the server BOOTS UP
    logger.info("Server booting up. Verifying cloud database tables...")
    try:
        async with async_engine.begin() as conn:
            # PostgreSQL natively interprets this as "IF NOT EXISTS"
            # If the tables are already there, it automatically skips them safely!
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables verified and ready.")
    except Exception as e:
        logger.critical(f"Database initialization failed on boot: {e}")
        raise e

    yield  # The server stays open and handles incoming requests right here

    # Everything AFTER 'yield' would run when the server SHUTS DOWN
    logger.info("Server shutting down. Cleaning up connections...")


# 2. Pass the lifespan hook into your FastAPI app instance

app = FastAPI(
    title="Production Incident Analyzer & Recommendation Engine",
    version="2.0.0"
)

async def get_db_session():
        """
        FastAPI Dependency that yields an active database session.
        It automatically opens a connection before the request starts,
        and guarantees it closes securely after the request finishes.
        """
        async with AsyncSessionFactory() as session:
            yield session


@app.post("/api/v1/analyze-incident", response_model=RecommendedMitigation)
async def analyze_incident(
        incident: ActiveIncident,
        session: AsyncSession = Depends(get_db_session)
):
    try:
        # 1. Initialize our engines and database assistant
        repo = PostgresIncidentRepository(session)
        matcher = KeywordIncidentMatcher()
        llm_client = OpenAILLMClient()

        # 2. Fetch historical context pool from the Neon cloud database
        historical_pool = await repo.get_historical_pool()

        # 3. Filter down to relevant historical context using our matcher
        matched_context = matcher.find_similar_incidents(
            active_incident=incident,
            history=historical_pool
        )

        # 4. Generate the final automated intelligence mitigation recommendation
        recommendation = await llm_client.generate_mitigation(
            active_incident=incident,
            context=matched_context
        )

        return recommendation

    except Exception as e:
        # If anything goes wrong inside our cloud/logic layers, return a clean HTTP error
        raise HTTPException(status_code=500, detail=f"Internal Pipeline Error: {str(e)}")