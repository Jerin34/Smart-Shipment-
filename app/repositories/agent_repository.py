from sqlalchemy import select,func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.delivery_agent import  DeliveryAgent
from app.models.shipment_assignment import ShipmentAssignment
from app.models.user import User

class AgentRepository:
    def __init__(self,db:AsyncSession):
        self.db = db
    async def create(self,agent:DeliveryAgent)->DeliveryAgent:
        self.db.add(agent)
        await self.db.flush()
        await self.db.refresh(agent)
        return agent
        
    async def get_by_id(self,agent_id:int,for_update:bool=False) ->DeliveryAgent |None:
        stmt = (
            select(DeliveryAgent).options(selectinload(DeliveryAgent.user)).where(DeliveryAgent.id == agent_id)
        )
        if for_update:
            stmt = stmt.with_for_update()
        result  = await self.db.execute(stmt)
        return result.scalar_one_or_none()  
    
    async def get_by_user_id(self,user_id:int) -> DeliveryAgent |None:
        stmt = (
            select(DeliveryAgent).options(selectinload(DeliveryAgent.user)).where(DeliveryAgent.user_id == user_id)
        )
        result =await self.db.execute(stmt)
        return result.scalar_one_or_none()
    async def list_agents(self,service_city:str|None=None,is_available:bool|None=None) -> list[DeliveryAgent]:
        stmt = (
            select(DeliveryAgent).options(selectinload(DeliveryAgent.user))
        )
        if service_city:
            stmt = stmt.where(DeliveryAgent.service_city == service_city)
        if is_available:
            stmt = stmt.where(DeliveryAgent.is_available == is_available)
        stmt = stmt.order_by(DeliveryAgent.id.asc())
        result = await self.db.execute(stmt)
        return result.scalars().all()
    async def get_current_workload(self,agent_id:int) -> int:
        stmt = (
            select(func.count(ShipmentAssignment.id)).where(ShipmentAssignment.agent_id == agent_id,ShipmentAssignment.ended_at.is_(None))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()
    
    async def update(self,agent:DeliveryAgent) -> DeliveryAgent:
        await self.db.flush()
        await self.db.refresh(agent)
        return agent
    
    async def get_eligible_agents(self,destination_city:str) -> list[tuple[DeliveryAgent,int]]:
        workload  =(select(func.count(ShipmentAssignment.id)).where(ShipmentAssignment.agent_id == DeliveryAgent.id,ShipmentAssignment.ended_at.is_(None)).correlate(DeliveryAgent).scalar_subquery())
        stmt = (
            select(DeliveryAgent,workload.label("current_workload")).join(User,DeliveryAgent.user_id == User.id).options(selectinload(DeliveryAgent.user)).where(DeliveryAgent.service_city == destination_city,DeliveryAgent.is_available.is_(True),User.is_active.is_(True),workload < DeliveryAgent.max_capacity).order_by(workload.asc(),DeliveryAgent.id.asc())
        )
        result = await self.db.execute(stmt)
        return [
            (agent,current_workload) 
            for agent,current_workload in result.all()
        ]