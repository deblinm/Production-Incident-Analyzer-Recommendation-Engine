from contextlib import asynccontextmanager
from fastapi import FastAPI
from api.routes import router as incident_router
from loguru import logger
from infrastructure.database import init_db
from infrastructure.models import TicketDetailsTable
from api.routes import router as incident_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Base.metadata now contains 'ticket_details'
    await init_db()
    yield

app = FastAPI(
    title="Production Incident Analyzer API",
    description="RAG-powered Incident Intelligence Engine using Vector Search and Groq LLM",
    version="1.0.0"
)

# Register incident router
app.include_router(incident_router)

@app.get("/", tags=["Health Check"])
async def root():
    return {
        "status": "online",
        "service": "Production Incident Analyzer API",
        "version": "1.0.0"
    }

