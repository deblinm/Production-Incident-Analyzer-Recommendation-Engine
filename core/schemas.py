from enum import  StrEnum
from typing import Optional, List
from datetime import  datetime, timezone
from pydantic import BaseModel, Field


class IncidentSeverity(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ActiveIncident (BaseModel):
    id : Optional[int] = None
    service_name : str
    error_message : str
    severity : IncidentSeverity
    timestamp : datetime = Field(default_factory= lambda: datetime.now(timezone.utc))


class HistoricalIncident (ActiveIncident):
    root_cause : str
    resolution_steps : str

class RecommendedMitigation (BaseModel):
    predicted_root_cause: str
    action_items : List[str]
    confidence_score : float
    risk_level : str




