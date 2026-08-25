from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from core.interfaces import AbstractIncidentRepository
from core.schemas import IncidentCreate
from infrastructure.models import TicketDetailsTable


class IncidentRepository (AbstractIncidentRepository):

    def __init__(self, session : AsyncSession):
        self.session = session


    async def create_incident (self, incident_data : IncidentCreate, embedding: list[float]) -> TicketDetailsTable:
        ##Inserts a new incident into the ticket_details table along with its vector embedding..
        data_dict  = incident_data.model_dump()

        # 1. Unpack Pydantic schema into the SQLAlchemy model instance

        db_incident = TicketDetailsTable(**data_dict,embedding=embedding)

        # 2. Add to session and commit transaction
        self.session.add(db_incident)
        await self.session.commit()

        # 3. Refresh to populate DB-generated fields (id, timestamp)
        await self.session.refresh(db_incident)

        return db_incident

    async def get_by_ticket_id (self, ticket_id: str) -> TicketDetailsTable | None:
        ##Fetches an incident by its external ticket_id.

        query = select(TicketDetailsTable).where(TicketDetailsTable.ticket_id == ticket_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def find_similar_incidents( self,  query_embedding: list[float], limit: int = 3 ) -> list[TicketDetailsTable]:
        """Performs vector similarity search in PostgreSQL to return top matching past tickets."""
        """
        Finds top K semantically similar historical tickets using pgvector cosine distance.
        Filter prioritizing the same CI_Name (service_name) with fallback to global vectors.
        """
        # Search cosine distance (<=> operator in pgvector)
        query = (
            select(TicketDetailsTable)
            .order_by(TicketDetailsTable.embedding.cosine_distance(query_embedding))
            .limit(limit)
        )

        result = await self.session.execute(query)
        return list(result.scalars().all())