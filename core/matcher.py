from typing import List
from core.interfaces import AbstractIncidentMatcher
from core.schemas import ActiveIncident, HistoricalIncident


class KeywordIncidentMatcher (AbstractIncidentMatcher) :
    def find_similar_incidents(self, active_incident: ActiveIncident, history: List[HistoricalIncident]) -> List[HistoricalIncident]:
        matching_cases = []
        for case in history:
            if case.service_name == active_incident.service_name:
                matching_cases.append(case)

        return matching_cases