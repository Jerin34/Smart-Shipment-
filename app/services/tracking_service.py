from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from pydantic import ValidationError

from app.core.enums import UserRole
from app.core.exceptions import NotFoundError, ForbiddenError

from app.models.user import User
from app.models.delivery_agent import DeliveryAgent
from app.models.shipment_assignment import ShipmentAssignment

from app.repositories.shipment_repository import ShipmentRepository
from app.repositories.tracking_repository import TrackingRepository

from app.schemas.shipment import ShipmentResponse
from app.schemas.tracking import (
    PublicTrackingResponse,
    PublicTrackingEvent,
    PrivateTrackingResponse,
    TrackingEventResponse
)

from app.services.cache_service import cache_service
from app.utils.cache_keys import public_tracking_cache_key

class TrackingService:

    def __init__(self, db: AsyncSession):

        self.db = db

        self.shipment_repository = ShipmentRepository(db)

        self.tracking_repository = TrackingRepository(db)

    # 1. Public shipment tracking

    async def get_public_tracking(
        self,
        tracking_number: str
    ) -> PublicTrackingResponse:

        tracking_number = tracking_number.strip().upper()

        cache_key = public_tracking_cache_key(tracking_number)

        # 1. Check Redis cache

        cached_data = await cache_service.get(cache_key)

        if cached_data is not None:

            try:

                return PublicTrackingResponse.model_validate_json(
                    cached_data
                )

            except ValidationError:

                await cache_service.delete(cache_key)

        # 2. Cache miss: Query PostgreSQL

        shipment = (
            await self.shipment_repository.get_by_tracking_number(
                tracking_number
            )
        )

        if shipment is None:
            raise NotFoundError("Shipment not found")

        events = await self.tracking_repository.get_by_shipment_id(
            shipment.id
        )

        # 3. Build response

        response = PublicTrackingResponse(
            tracking_number=shipment.tracking_number,
            status=shipment.status,
            estimated_delivery_at=shipment.estimated_delivery_at,
            delivered_at=shipment.delivered_at,
            events=[
                PublicTrackingEvent(
                    status=event.new_status,
                    created_at=event.created_at
                )
                for event in events
            ]
        )

        # 4. Store response in Redis

        await cache_service.set(
            key=cache_key,
            value=response.model_dump_json()
        )

        return response

    async def get_private_tracking(
        self,
        tracking_number: str,
        current_user: User
    ) -> PrivateTrackingResponse:

        shipment = (
            await self.shipment_repository.get_by_tracking_number(
                tracking_number.strip().upper()
            )
        )

        if shipment is None:
            raise NotFoundError("Shipment not found")

        # Customer authorization

        if current_user.role == UserRole.CUSTOMER:

            if shipment.sender_id != current_user.id:
                raise NotFoundError("Shipment not found")

        # Delivery agent authorization

        elif current_user.role == UserRole.DELIVERY_AGENT:

            statement = (
                select(ShipmentAssignment.id)
                .join(
                    DeliveryAgent,
                    ShipmentAssignment.agent_id == DeliveryAgent.id
                )
                .where(
                    ShipmentAssignment.shipment_id == shipment.id,
                    ShipmentAssignment.ended_at.is_(None),
                    DeliveryAgent.user_id == current_user.id
                )
                .limit(1)
            )

            result = await self.db.execute(statement)

            if result.scalar_one_or_none() is None:
                raise NotFoundError("Shipment not found")

        # Administrator authorization

        elif current_user.role != UserRole.ADMIN:

            raise ForbiddenError("Access denied")

        # Retrieve tracking history

        events = await self.tracking_repository.get_by_shipment_id(
            shipment.id
        )

        return PrivateTrackingResponse(
            shipment=ShipmentResponse.model_validate(shipment),
            events=[
                TrackingEventResponse.model_validate(event)
                for event in events
            ]
        )