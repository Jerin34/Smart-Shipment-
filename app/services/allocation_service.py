from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.shipment_assignment import ShipmentAssignment
from app.models.tracking_event import TrackingEvent
from app.models.audit_log import AuditLog

from app.repositories.shipment_repository import ShipmentRepository
from app.repositories.agent_repository import AgentRepository

from app.services.cache_service import invalidate_public_tracking

from app.core.enums import ShipmentStatus, UserRole
from app.core.exceptions import (
    ConflictError,
    NotFoundError,
    ForbiddenError
)


class AllocationService:
    def __init__(self,db:AsyncSession):
        self.db  = db
        self.shipment_repository = ShipmentRepository(db)
        self.agent_repository = AgentRepository(db)
        
    async def assign_shipment(self,shipment_id:int,current_user:User)->dict:
        if current_user.role != UserRole.ADMIN:
            raise ForbiddenError("Only administrators can assign shipment")
        try:
            shipment = await self.shipment_repository.get_by_id(shipment_id,for_update=True)
            if shipment is None:
                   raise NotFoundError("Shipment not found")
            if shipment.status != ShipmentStatus.CREATED:
                raise ConflictError(
                    "Only CREATED shipments can be assigned"
                )
            candidates = await self.agent_repository.get_eligible_agents(
                shipment.destination_city
            )
            selected_agent = None
            current_workload = 0
            for candidate, _ in candidates:
                agent = await self.agent_repository.get_by_id(candidate.id,for_update=True)
                if agent is None:
                    continue
                await self.db.refresh(agent)
                await self.db.refresh(agent,["user"])
                if not agent.is_available:
                    continue
                if not agent.user.is_active:
                    continue

                if agent.user.role != UserRole.DELIVERY_AGENT:
                    continue

                if agent.service_city != shipment.destination_city:
                    continue
                workload = (
                    await self.agent_repository.get_current_workload(agent.id)
                )
                if workload >= agent.max_capacity:
                    continue
                selected_agent = agent
                current_workload = workload
                break
            if selected_agent is None:
                raise ConflictError(
                    "No eligible delivery agent available"
                )
            assignment = ShipmentAssignment(
                 shipment_id=shipment.id,
                agent_id=selected_agent.id,
                assigned_by=current_user.id
            )
            self.db.add(assignment)
            previous_status = shipment.status
            shipment.status = ShipmentStatus.ASSIGNED
            
            tracking_event = TrackingEvent(
                shipment_id=shipment.id,
                previous_status=previous_status,
                new_status=ShipmentStatus.ASSIGNED,
                changed_by=current_user.id,
                remarks="Delivery agent allocated"
                )
            self.db.add(tracking_event)
            audit_log = AuditLog(
                actor_id=current_user.id,
                action="SHIPMENT_ASSIGNED",
                entity_type="SHIPMENT",
                entity_id=shipment.id,
                details={
                    "agent_id": selected_agent.id,
                    "previous_status": previous_status.value,
                    "new_status": ShipmentStatus.ASSIGNED.value
                }
            )
            self.db.add(audit_log)

            await self.db.flush()
            await self.db.refresh(assignment)
            response = {
                "message": "Shipment assigned successfully",
                "assignment_id": assignment.id,
                "shipment_id": shipment.id,
                "tracking_number": shipment.tracking_number,
                "agent_id": selected_agent.id,
                "agent_name": selected_agent.user.name,
                "service_city": selected_agent.service_city,
                "status": shipment.status.value,
                "current_workload": current_workload + 1,
                "remaining_capacity": (
                    selected_agent.max_capacity
                    - current_workload
                    - 1
                )
            }
            await self.db.commit()
            await invalidate_public_tracking(shipment.tracking_number)
            return response
        except Exception:
            await self.db.rollback()
            raise 
    async def get_assignment_history(self,shipment_id:int,current_user:User)->list[dict]:
        shipment  = await self.shipment_repository.get_by_id(shipment_id)
        if shipment is None:
            raise NotFoundError("Shipment not found")
        if current_user.role == UserRole.CUSTOMER:
            if shipment.sender_id != current_user.id:
                raise NotFoundError("shipment Not Found")
        elif current_user.role != UserRole.ADMIN:
            raise ForbiddenError("Access denied")
        stmt = (select(ShipmentAssignment).where(ShipmentAssignment.shipment_id == shipment_id).order_by(
            ShipmentAssignment.created_at.asc(),ShipmentAssignment.id.asc()
        ))
        result = await self.db.execute(stmt)
        assignments = result.scalars().all()
        return [
            
            {
                "assignment_id": assignment.id,
                "shipment_id": assignment.shipment_id,
                "agent_id": assignment.agent_id,
                "assigned_by": assignment.assigned_by,
                "created_at": assignment.created_at,
                "ended_at": assignment.ended_at,
                "is_active": assignment.ended_at is None
            }
            for assignment in assignments
        ]
            
            
        
