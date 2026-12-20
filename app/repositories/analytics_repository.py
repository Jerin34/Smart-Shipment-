from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import ShipmentStatus, UserRole
from app.core.shipment_rules import TERMINAL_STATUSES

from app.models.shipment import Shipment
from app.models.user import User
from app.models.delivery_agent import DeliveryAgent
from app.models.shipment_assignment import ShipmentAssignment

class AnalyticsRepository:

    def __init__(self, db: AsyncSession):

        self.db = db

    # 1. Shipment statistics

    async def get_shipment_metrics(
        self,
        as_of: datetime
    ) -> dict:
        statement = (
            select(
                Shipment.status,

                func.count(Shipment.id).label("total"),

                func.count(Shipment.id).filter(
                    Shipment.estimated_delivery_at < as_of,
                    Shipment.status.not_in(TERMINAL_STATUSES)
                ).label("overdue"),

                func.count(Shipment.id).filter(
                    Shipment.status == ShipmentStatus.DELIVERED,
                    Shipment.delivered_at <= Shipment.estimated_delivery_at
                ).label("on_time")
            )
            .group_by(Shipment.status)
        )

        result = await self.db.execute(statement)

        rows = result.all()

        status_counts = {
            status: 0
            for status in ShipmentStatus
        }

        overdue_shipments = 0

        on_time_deliveries = 0

        for row in rows:

            status_counts[row.status] = row.total

            overdue_shipments += row.overdue

            on_time_deliveries += row.on_time

        return {
            "total_shipments": sum(status_counts.values()),
            "status_counts": status_counts,
            "overdue_shipments": overdue_shipments,
            "on_time_deliveries": on_time_deliveries
        }
    async def get_agent_metrics(self) -> dict:
        active_assignments = (
            select(func.count(ShipmentAssignment.id)).where(ShipmentAssignment.ended_at.is_(None)).scalar_subquery()
        )
        statement = (select(func.count(DeliveryAgent.id).label("total_agents"),func.count(DeliveryAgent.id).filter(DeliveryAgent.is_available.is_(True),User.is_active.is_(True),
                                                                                                                   User.role== UserRole.DELIVERY_AGENT).label("available_agents"),
            active_assignments.label("active_assignments")).select_from(DeliveryAgent).join(User,DeliveryAgent.user_id == User.id))
        result = await self.db.execute(statement)
        return dict(result.one()._mapping)
    async def get_city_metrics(self,as_of:datetime) -> list[dict]:
         statement = (
            select(
                Shipment.destination_city,

                func.count(
                    Shipment.id
                ).label("total_shipments"),

                func.count(Shipment.id).filter(
                    Shipment.status == ShipmentStatus.DELIVERED
                ).label("delivered_shipments"),

                func.count(Shipment.id).filter(
                    Shipment.status == ShipmentStatus.FAILED
                ).label("failed_shipments"),

                func.count(Shipment.id).filter(
                    Shipment.estimated_delivery_at < as_of,
                    Shipment.status.not_in(TERMINAL_STATUSES)
                ).label("overdue_shipments")
            )
            .group_by(Shipment.destination_city)
            .order_by(
                func.count(Shipment.id).desc(),
                Shipment.destination_city.asc()
            )
        )
         result = await self.db.execute(statement)
         return [dict(row._mapping)
                 for row in result.all()]
        
        