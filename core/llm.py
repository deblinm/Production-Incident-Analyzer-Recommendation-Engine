from typing import List
from core.interfaces import AbstractLLMClient
from core.schemas import ActiveIncident, HistoricalIncident, RecommendedMitigation

class MockLLMClient(AbstractLLMClient):
    def generate_mitigation(self, active_incident: ActiveIncident, context: List[HistoricalIncident]) -> RecommendedMitigation:
        return RecommendedMitigation(
            predicted_root_cause="Database connection pool exhaustion due to traffic spike.",
            action_items=["Scale database connections", "Restart payment service pods"],
            confidence_score=0.92,
            risk_level="LOW"
        )