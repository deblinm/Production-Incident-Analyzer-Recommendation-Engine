from abc import  abstractmethod,ABC
from typing import List

from core.schemas import ActiveIncident,HistoricalIncident,RecommendedMitigation


class AbstractIncidentMatcher (ABC):
    @abstractmethod
    def find_similar_incidents (self, active_incident: ActiveIncident,history: List[HistoricalIncident]):
        return List[HistoricalIncident]


class AbstractLLMClient(ABC) :
    @abstractmethod
    def generate_mitigation (self, active_incident: ActiveIncident, context: List[HistoricalIncident]):
        return RecommendedMitigation


class AbstractIncidentRepository (ABC):
    @abstractmethod
    async def get_active_incidents (self) -> List[ActiveIncident]:
        """Fetch all unresolved incidents from the cloud infrastructure layer."""
        pass

    @abstractmethod
    async def get_historical_pool (self) -> List[HistoricalIncident]:
        """Fetch historical cases to provide context for the intelligence engine."""
        pass