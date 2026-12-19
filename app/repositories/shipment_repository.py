
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.shipment import Shipment
from app.core.enums import ShipmentStatus, ShipmentPriority

from datetime import datetime, timezone

from app.core.shipment_rules import TERMINAL_STATUSES
class ShipmentRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, shipment: Shipment) -> Shipment:

        self.db.add(shipment)

        await self.db.flush()
        await self.db.refresh(shipment)

        return shipment

    async def get_by_id(
        self,
        shipment_id: int,
        for_update: bool = False
    ) -> Shipment | None:

        statement = select(Shipment).where(
            Shipment.id == shipment_id
        )

        if for_update:
            statement = statement.with_for_update()

        result = await self.db.execute(statement)

        return result.scalar_one_or_none()

    async def get_by_tracking_number(
        self,
        tracking_number: str
    ) -> Shipment | None:

        statement = select(Shipment).where(
            Shipment.tracking_number == tracking_number
        )

        result = await self.db.execute(statement)

        return result.scalar_one_or_none()

    def _build_filters(
        self,
        sender_id: int | None = None,
        status: ShipmentStatus | None = None,
        priority: ShipmentPriority | None = None
    ):

        filters = []

        if sender_id is not None:
            filters.append(
                Shipment.sender_id == sender_id
            )

        if status is not None:
            filters.append(
                Shipment.status == status
            )

        if priority is not None:
            filters.append(
                Shipment.priority == priority
            )

        return filters

    async def list_shipments(
        self,
        sender_id: int | None = None,
        status: ShipmentStatus | None = None,
        priority: ShipmentPriority | None = None,
        offset: int = 0,
        limit: int = 20
    ) -> list[Shipment]:

        filters = self._build_filters(
            sender_id, status, priority
        )

        statement = (
            select(Shipment)
            .where(*filters)
            .order_by(
                Shipment.created_at.desc(),
                Shipment.id.desc()
            )
            .offset(offset)
            .limit(limit)
        )

        result = await self.db.execute(statement)

        return list(result.scalars().all())

    async def count_shipments(
        self,
        sender_id: int | None = None,
        status: ShipmentStatus | None = None,
        priority: ShipmentPriority | None = None
    ) -> int:

        filters = self._build_filters(
            sender_id, status, priority
        )

        statement = (
            select(func.count(Shipment.id))
            .where(*filters)
        )

        result = await self.db.execute(statement)

        return result.scalar_one()

    async def update(
        self,
        shipment: Shipment
    ) -> Shipment:

        await self.db.flush()
        await self.db.refresh(shipment)

        return shipment
    async def list_overdue_shipments(
        self,
        offset: int = 0,
        limit: int = 20
    ) -> list[Shipment]:

        statement = (
            select(Shipment)
            .where(
                Shipment.estimated_delivery_at
                < datetime.now(timezone.utc),

                Shipment.status.not_in(TERMINAL_STATUSES)
            )
            .order_by(
                Shipment.estimated_delivery_at.asc(),
                Shipment.id.asc()
            )
            .offset(offset)
            .limit(limit)
        )

        result = await self.db.execute(statement)

        return list(result.scalars().all())