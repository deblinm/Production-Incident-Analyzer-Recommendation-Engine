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