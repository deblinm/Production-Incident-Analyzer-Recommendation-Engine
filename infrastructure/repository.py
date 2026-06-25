from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from core.interfaces import AbstractIncidentRepository
from core.schemas import ActiveIncident,HistoricalIncident
from infrastructure.models import ActiveIncidentTable, HistoricalIncidentTable
from typing import List


class PostgresIncidentRepository (AbstractIncidentRepository):

    def __init__(self, session : AsyncSession):
        self.session = session


    async def get_active_incidents (self) -> List[ActiveIncident]:
        statement = select(ActiveIncidentTable)
        result = await self.session.execute(statement)
        db_rows = result.scalars().all()
        clean_obj = []

        for rows in db_rows:
            orm = ActiveIncident(
                service_name= rows.service_name,
                error_message =rows.error_message,
                severity = rows.severity
            )

            clean_obj.append(orm)

        return  clean_obj

    async def get_historical_pool(self) -> List[HistoricalIncident]:
        hist_statement = select(HistoricalIncidentTable)
        hist_res = await self.session.execute(hist_statement)
        hist_db_rows = hist_res.scalars().all()

        clean_orm_hist = []

        for row in hist_db_rows:
            hist_orm = HistoricalIncident(
                service_name=row.service_name,
                error_message=row.error_message,
                severity=row.severity,
                root_cause = row.root_cause,
                resolution_steps = row.resolution_steps

            )

            clean_orm_hist.append( (hist_orm))

        return  clean_orm_hist


