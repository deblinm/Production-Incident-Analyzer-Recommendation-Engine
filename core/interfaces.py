from abc import ABC, abstractmethod
from typing import List
from core.schemas import IncidentCreate, HistoricalIncident, RecommendedMitigation, IncidentSearchQuery


class AbstractIncidentRepository(ABC):
    @abstractmethod
    async def create_incident(self, payload: IncidentCreate, embedding: List[float]) -> HistoricalIncident:
        """Saves a new incident ticket and its embedding vector into the database."""
        pass

    @abstractmethod
    async def find_similar_incidents(self, query_embedding: List[float], limit: int = 3) -> List[HistoricalIncident]:
        """Performs vector similarity search in PostgreSQL to return top matching past tickets."""
        pass


class AbstractLLMClient(ABC):
    @abstractmethod
    async def generate_mitigation(self, active_summary: str, active_description: str, past_tickets: List[HistoricalIncident]) -> str:
        """Generates resolution advice based on active issue and matched historical context."""
        pass