from sqlalchemy import Column, Integer, Identity, String, TEXT, Enum, DateTime, func
from pgvector.sqlalchemy import Vector
from core.schemas import  IncidentSeverity
from infrastructure.database import Base


class TicketDetailsTable(Base):
    __tablename__ = "ticket_details"
    # Internal Database Primary Key
    id = Column(Integer, Identity(start=1, increment= 1), primary_key=True)
    # ServiceNow Ticket ID
    ticket_id = Column(String(50), unique=True, index=True, nullable=False)

    #More details about the ticket
    application_name = Column(String(500), nullable=False)
    severity = Column(Enum(IncidentSeverity), nullable=False)
    summary = Column(String(3000), nullable=False)
    description = Column(TEXT, nullable=False)
    root_cause = Column(TEXT, nullable=False)
    resolution_steps = Column(TEXT, nullable=False)

    # Stores semantic vector representation (384 dimensions for all-MiniLM-L6-v2)
    embedding = Column(Vector(384), nullable=True)

    # PostgreSQL handles the default timestamp automatically
    timestamp = Column(DateTime(timezone=True), server_default=func.now())