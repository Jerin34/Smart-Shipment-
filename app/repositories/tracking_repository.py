from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tracking_event import TrackingEvent

class TrackingRepository:
    def __init__(self,db:AsyncSession):
        self.db = db
        
    async def create(
        self,event:TrackingEvent
    ) -> TrackingEvent:
        self.db.add(event)
        await self.db.flush()
        await self.db.refresh(event)
        return event
    
    async  def get_by_shipment_id(
        self,shipment_id:int
    ) -> list[TrackingEvent]:
        statement = (select(TrackingEvent).where(TrackingEvent.shipment_id == shipment_id).order_by(
            TrackingEvent.created_at.asc(),TrackingEvent.id.asc()
        ))
        result = await self.db.execute(statement)
        return list(result.scalars().all())
    async def get_latest_event(self,shipment_id:int)-> TrackingEvent|None:
        statement = (select(TrackingEvent).where(TrackingEvent.shipment_id == shipment_id).order_by(TrackingEvent.created_at.desc(),TrackingEvent.id.desc()).limit(1))
        result = await self.db.execute(statement)
        return result.scalar_one_or_none()
        
        