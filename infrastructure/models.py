import datetime
from sqlalchemy import Column, Integer, Identity, String, TEXT, Enum, DateTime
from sqlalchemy.orm import DeclarativeBase
from core.schemas import  IncidentSeverity

class Base (DeclarativeBase):
    pass


class ActiveIncidentTable (Base):
    __tablename__ = "active_incidents"
    id = Column(Integer, Identity(start=1, increment= 1), primary_key=True)
    service_name = Column (String (500))
    error_message = Column (TEXT)
    severity = Column (Enum (IncidentSeverity))
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.datetime.now(datetime.timezone.utc))

class HistoricalIncidentTable (Base):
    __tablename__ = "historical_incidents"
    id = Column(Integer, Identity(start=1, increment= 1),primary_key=True)
    service_name = Column (String (500))
    error_message = Column (TEXT )
    severity = Column (Enum (IncidentSeverity))
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.datetime.now(datetime.timezone.utc))
    root_cause = Column (TEXT)
    resolution_steps = Column (TEXT)



