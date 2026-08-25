from enum import  StrEnum
from typing import Optional, List
from datetime import  datetime, timezone
from pydantic import BaseModel, Field


class IncidentSeverity(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class IncidentBase(BaseModel):
    ticket_id: str  # ServiceNow Ticket Number (e.g., "INC0012345 or SR123456")
    application_name: str #application name here
    severity: IncidentSeverity
    summary: str  #short summary of what the incident or service request is about
    description: str  ##detailed description of what the incident or service request is about
    root_cause : Optional[str]  ##root cause of how the incident occurred. Can be skipped for service request.
    resolution_steps: str  ## detailed steps on what action was performed

# Input schema: User passes ticket_id from ServiceNow along with details
class IncidentCreate(IncidentBase):
    pass

# 2. Used when querying vector search for an active breaking incident
class IncidentSearchQuery(BaseModel):
    application_name: str
    summary: str
    description: str
    severity: Optional[IncidentSeverity] = IncidentSeverity.MEDIUM


# Output schema: Includes internal database metadata (DB primary key + timestamp)
class HistoricalIncident(IncidentBase):
    id: int
    created_at: datetime


class ActiveIncident(IncidentBase):
    pass

class RecommendedMitigation(BaseModel):
    predicted_root_cause: str
    action_items: List[str]
    confidence_score: float
    risk_level: str




