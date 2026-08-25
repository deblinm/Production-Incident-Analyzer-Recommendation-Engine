from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import  logger
from infrastructure.database import get_db_session
from infrastructure.repository import IncidentRepository
from core.schemas import IncidentCreate, IncidentSearchQuery
from core.embeddings import generate_incident_embedding
from core.llm import generate_incident_mitigation


router = APIRouter (prefix="/incidents", tags=["Incidents"])

# ---------------------------------------------------------
# ROUTE 1: Insert New Ticket into DB
# ---------------------------------------------------------

@router.post("/", status_code=status.HTTP_201_CREATED)
@logger.catch
async  def create_and_store_incident(
payload: IncidentCreate,
session: AsyncSession = Depends(get_db_session)
):
    """
        1. Generates text embedding for incoming ticket.
        2. Saves the ticket details + vector array into PostgreSQL repository.
    """

    try:
        # Generate 384-dim embedding vector
        vector = generate_incident_embedding(
            service_name=payload.application_name,
            summary=payload.summary,
            description=payload.description
        )

        repo = IncidentRepository(session)

        # Save to database (adjust function call based on your repository method)
        new_ticket = await repo.create_incident(payload, embedding=vector)

        return {
            "status": "success",
            "message": "Incident ticket stored successfully",
            "ticket_id": new_ticket.ticket_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------------------------------------------------------
# ROUTE 2: Vector Search + LLM Analysis
# ---------------------------------------------------------


@router.post("/analyze", status_code=status.HTTP_200_OK)
async def search_and_analyze_incident (
payload: IncidentSearchQuery,
session: AsyncSession = Depends(get_db_session)
):
    try:
        # Generate embedding vector for query
        query_vector = generate_incident_embedding(
            service_name=payload.application_name,
            summary=payload.summary,
            description=payload.description
        )

        repo = IncidentRepository(session)

        # Vector search in Postgres for top 3 similar past tickets
        similar_tickets = await repo.find_similar_incidents(
        query_embedding=query_vector,
        limit=3
        )

        # Send past tickets + active issue to Groq LLM
        ai_mitigation = await generate_incident_mitigation(
        active_summary=payload.summary,
        active_description=payload.description,
        historical_tickets=similar_tickets
        )

        return {
            "status": "success",
            "matched_tickets_count": len(similar_tickets),
            "matched_tickets": [
            {
                "ticket_id": getattr(ticket, "ticket_id", "N/A"),
                "summary": ticket.summary,
                "resolution_steps": ticket.resolution_steps
            }
            for ticket in similar_tickets
            ],
            "ai_suggested_resolution": ai_mitigation
         }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))





