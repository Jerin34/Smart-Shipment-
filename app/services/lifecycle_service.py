from datetime import datetime,timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserRole,ShipmentStatus

from app.core.exceptions import (
    ForbiddenError,NotFoundError,ConflictError
)
from app.core.shipment_rules import ( is_valid_transition,TERMINAL_STATUSES)
from app.models.user import User
from app.models.delivery_agent import DeliveryAgent
from app.models.shipment_assignment import ShipmentAssignment
from app.models.tracking_event import TrackingEvent
from app.models.audit_log import AuditLog

from app.repositories.shipment_repository import ShipmentRepository
from app.repositories.tracking_repository import TrackingRepository

from app.services.cache_service import invalidate_public_tracking

from app.schemas.tracking import (
    ShipmentStatusUpdate,ShipmentStatusUpdateResponse
)

class LifecycleService:
    def __init__(self,db:AsyncSession):
        self.db = db
        self.shipment_repository = ShipmentRepository(db)
        self.tracking_repository = TrackingRepository(db)
        
    async def update_status(self,shipment_id:int,data:ShipmentStatusUpdate,current_user:User) -> ShipmentStatusUpdateResponse:
        if current_user.role != UserRole.DELIVERY_AGENT:
            raise ForbiddenError("Only delivery agents can update shipment status")
        try:
            shipment = await self.shipment_repository.get_by_id(shipment_id,for_update=True)
            if shipment is None:
                raise NotFoundError("Shipment not found")
            statement = (select(ShipmentAssignment).join(DeliveryAgent,ShipmentAssignment.agent_id == DeliveryAgent.id).where(
                ShipmentAssignment.shipment_id == shipment_id,ShipmentAssignment.ended_at.is_(None),DeliveryAgent.user_id == current_user.id
            ).with_for_update(of=ShipmentAssignment))
            result = await self.db.execute(statement)
            assignment = result.scalar_one_or_none()
            if assignment is None:
                raise ForbiddenError("You are not assigned to this shipment")
            
            previous_status = shipment.status
            new_status = data.status
            agent_allowed_statuses = {
                ShipmentStatus.PICKED_UP,
                ShipmentStatus.IN_TRANSIT,
                ShipmentStatus.OUT_FOR_DELIVERY,
                ShipmentStatus.DELIVERED,
                ShipmentStatus.FAILED
            }
            if new_status not in agent_allowed_statuses:
                raise ForbiddenError(
                    "You cannot set this shipment status"
            )
            if not is_valid_transition(
                previous_status,
                new_status
            ):
                raise ConflictError(
                    f"Invalid status transition from "
                    f"{previous_status.value} to "
                    f"{new_status.value}"
                )
            
            now = datetime.now(timezone.utc)
            shipment.status = new_status
            if new_status == ShipmentStatus.DELIVERED:
                shipment.delivered_at = now

            if new_status in TERMINAL_STATUSES:
                assignment.ended_at = now

            event = TrackingEvent(
                shipment_id=shipment.id,
                previous_status=previous_status,
                new_status=new_status,
                changed_by=current_user.id,
                remarks=data.remarks
            )

            await self.tracking_repository.create(event)
            
            audit_log = AuditLog(
                actor_id=current_user.id,
                action="SHIPMENT_STATUS_UPDATED",
                entity_type="SHIPMENT",
                entity_id=shipment.id,
                details={
                    "previous_status": previous_status.value,
                    "new_status": new_status.value,
                    "agent_id": assignment.agent_id
                }
            )
            self.db.add(audit_log)
            await self.shipment_repository.update(shipment)
            response = ShipmentStatusUpdateResponse(
                shipment_id=shipment.id,
                tracking_number=shipment.tracking_number,
                previous_status=previous_status,
                current_status=new_status,
                message="Shipment status updated successfully",
                updated_at=shipment.updated_at
            )
            
            await self.db.commit()
            await invalidate_public_tracking(shipment.tracking_number)
            return response
        except Exception:
            await self.db.rollback()
            raise 