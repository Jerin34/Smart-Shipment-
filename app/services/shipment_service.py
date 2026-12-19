from datetime import datetime,timedelta,timezone
from math import ceil
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from app.core.enums import (
    UserRole,
    ShipmentStatus,
    ShipmentPriority
)

from app.core.exceptions import (
    NotFoundError,
    ForbiddenError,
    ConflictError
)

from app.services.cache_service import invalidate_public_tracking

from app.models.user import User
from app.models.shipment import Shipment
from app.models.tracking_event import TrackingEvent
from app.models.shipment_assignment import ShipmentAssignment

from app.repositories.shipment_repository import ShipmentRepository

from app.schemas.shipment import (
    ShipmentCreate,
    ShipmentUpdate,
    ShipmentResponse,
    ShipmentListResponse
)

from app.utils.tracking import generate_tracking_number


class ShipmentService:
    def __init__(self,db:AsyncSession):
        self.db = db
        self.repository = ShipmentRepository(db)
    def _estimate_delivery(
        self,
        priority: ShipmentPriority
    ) -> datetime:

        delivery_hours = {
            ShipmentPriority.HIGH: 24,
            ShipmentPriority.NORMAL: 48,
            ShipmentPriority.LOW: 72
        }

        return datetime.now(timezone.utc) + timedelta(
            hours=delivery_hours[priority]
        )
    async def create_shipment(
        self,
        data: ShipmentCreate,
        current_user: User
    ) -> Shipment:

        if current_user.role != UserRole.CUSTOMER:
            raise ForbiddenError(
                "Only customers can create shipments"
            )

        sender_id = current_user.id

        for attempt in range(3):

            try:
                shipment = Shipment(
                    **data.model_dump(),
                    tracking_number=generate_tracking_number(),
                    sender_id=sender_id,
                    status=ShipmentStatus.CREATED,
                    estimated_delivery_at=self._estimate_delivery(
                        data.priority
                    )
                )

                await self.repository.create(shipment)

                event = TrackingEvent(
                    shipment_id=shipment.id,
                    previous_status=None,
                    new_status=ShipmentStatus.CREATED,
                    changed_by=sender_id,
                    remarks="Shipment created"
                )

                self.db.add(event)

                await self.db.commit()

                return shipment

            except IntegrityError as exc:

                await self.db.rollback()

                if getattr(exc.orig, "sqlstate", None) != "23505":
                    raise

                if attempt == 2:
                    raise ConflictError(
                        "Unable to generate unique tracking number"
                    ) from exc

            except Exception:
                await self.db.rollback()
                raise

        raise ConflictError("Shipment creation failed")
    def _check_access(
        self,
        shipment: Shipment,
        current_user: User
    ) -> None:

        if current_user.role == UserRole.ADMIN:
            return

        if current_user.role == UserRole.CUSTOMER:

            if shipment.sender_id != current_user.id:
                raise NotFoundError("Shipment not found")

            return

        raise ForbiddenError("Shipment access denied")
    async def update_shipment(
        self,
        shipment_id: int,
        data: ShipmentUpdate,
        current_user: User
    ) -> Shipment:

        if current_user.role != UserRole.CUSTOMER:
            raise ForbiddenError(
                "Only customers can modify shipments"
            )

        try:

            shipment = await self.repository.get_by_id(
                shipment_id,
                for_update=True
            )

            if shipment is None:
                raise NotFoundError("Shipment not found")

            self._check_access(shipment, current_user)

            if shipment.status != ShipmentStatus.CREATED:
                raise ConflictError(
                    "Only CREATED shipments can be modified"
                )

            updates = data.model_dump(exclude_unset=True)

            if any(value is None for value in updates.values()):
                raise ConflictError(
                    "Shipment fields cannot be null"
                )

            if not updates:
                await self.db.commit()
                
                return shipment

            priority_changed = (
                "priority" in updates
                and updates["priority"] != shipment.priority
            )

            for field, value in updates.items():
                setattr(shipment, field, value)

            if priority_changed:
                shipment.estimated_delivery_at = (
                    self._estimate_delivery(shipment.priority)
                )

            await self.repository.update(shipment)

            await self.db.commit()
            await invalidate_public_tracking(shipment.tracking_number)

            return shipment

        except Exception:
            await self.db.rollback()
            raise    
    async def get_shipment(
        self,
        shipment_id: int,
        current_user: User
    ) -> Shipment:

        shipment = await self.repository.get_by_id(
            shipment_id
        )

        if shipment is None:
            raise NotFoundError("Shipment not found")

        self._check_access(shipment, current_user)

        return shipment
    async def list_shipments(
        self,
        current_user: User,
        status: ShipmentStatus | None = None,
        priority: ShipmentPriority | None = None,
        page: int = 1,
        limit: int = 20
    ) -> ShipmentListResponse:

        if current_user.role == UserRole.ADMIN:

            sender_id = None

        elif current_user.role == UserRole.CUSTOMER:

            sender_id = current_user.id

        else:

            raise ForbiddenError("Shipment access denied")

        if page < 1 or not 1 <= limit <= 100:
            raise ConflictError("Invalid pagination values")

        offset = (page - 1) * limit

        shipments = await self.repository.list_shipments(
            sender_id=sender_id,
            status=status,
            priority=priority,
            offset=offset,
            limit=limit
        )

        total = await self.repository.count_shipments(
            sender_id=sender_id,
            status=status,
            priority=priority
        )

        return ShipmentListResponse(
            items=[
                ShipmentResponse.model_validate(shipment)
                for shipment in shipments
            ],
            total=total,
            page=page,
            limit=limit,
            total_pages=ceil(total / limit)
        )
    async def cancel_shipment(
        self,
        shipment_id: int,
        current_user: User
    ) -> Shipment:

        if current_user.role != UserRole.CUSTOMER:
            raise ForbiddenError(
                "Only customers can cancel shipments"
            )

        try:

            shipment = await self.repository.get_by_id(
                shipment_id,
                for_update=True
            )

            if shipment is None:
                raise NotFoundError("Shipment not found")

            self._check_access(shipment, current_user)

            allowed_statuses = {
                ShipmentStatus.CREATED,
                ShipmentStatus.ASSIGNED
            }

            if shipment.status not in allowed_statuses:
                raise ConflictError(
                    "Shipment cannot be cancelled at its current status"
                )

            previous_status = shipment.status

            shipment.status = ShipmentStatus.CANCELLED

            statement = (
                select(ShipmentAssignment)
                .where(
                    ShipmentAssignment.shipment_id == shipment.id,
                    ShipmentAssignment.ended_at.is_(None)
                )
                .with_for_update()
            )

            result = await self.db.execute(statement)

            assignment = result.scalar_one_or_none()

            if assignment is not None:
                assignment.ended_at = datetime.now(timezone.utc)

            event = TrackingEvent(
                shipment_id=shipment.id,
                previous_status=previous_status,
                new_status=ShipmentStatus.CANCELLED,
                changed_by=current_user.id,
                remarks="Shipment cancelled by customer"
            )

            self.db.add(event)

            await self.repository.update(shipment)

            await self.db.commit()
            await invalidate_public_tracking(shipment.tracking_number)
            return shipment

        except Exception:
            await self.db.rollback()
            raise
        
        
    async def list_overdue_shipments(
        self,
        current_user: User,
        page: int = 1,
        limit: int = 20
    ) -> list[ShipmentResponse]:

        if current_user.role != UserRole.ADMIN:
            raise ForbiddenError(
                "Only administrators can view overdue shipments"
            )

        offset = (page - 1) * limit

        shipments = await self.repository.list_overdue_shipments(
            offset=offset,
            limit=limit
        )

        return [
            ShipmentResponse.model_validate(shipment)
            for shipment in shipments
        ]