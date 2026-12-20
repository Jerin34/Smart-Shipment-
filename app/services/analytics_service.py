from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserRole, ShipmentStatus
from app.core.exceptions import ForbiddenError

from app.models.user import User

from app.repositories.analytics_repository import AnalyticsRepository

from app.schemas.analytics import (
    ShipmentAnalytics,
    AgentAnalytics,
    DashboardResponse,
    CityAnalyticsResponse
)


class AnalyticsService:

    def __init__(self, db: AsyncSession):

        self.repository = AnalyticsRepository(db)

    # 1. Administrator authorization

    def _check_admin(self, current_user: User) -> None:

        if current_user.role != UserRole.ADMIN:

            raise ForbiddenError(
                "You are not authorized to access this resource"
            )

    # 2. Percentage calculation

    @staticmethod
    def _calculate_percentage(
        numerator: int,
        denominator: int
    ) -> float | None:

        if denominator == 0:
            return None

        return round(
            (numerator / denominator) * 100,
            2
        )

    # 3. Administrator dashboard

    async def get_dashboard(
        self,
        current_user: User
    ) -> DashboardResponse:

        self._check_admin(current_user)

        now = datetime.now(timezone.utc)

        shipment_metrics = (
            await self.repository.get_shipment_metrics(now)
        )

        agent_metrics = (
            await self.repository.get_agent_metrics()
        )

        status_counts = shipment_metrics["status_counts"]

        delivered = status_counts[ShipmentStatus.DELIVERED]

        failed = status_counts[ShipmentStatus.FAILED]

        delivery_success_rate = self._calculate_percentage(
            delivered,
            delivered + failed
        )

        on_time_delivery_rate = self._calculate_percentage(
            shipment_metrics["on_time_deliveries"],
            delivered
        )

        return DashboardResponse(
            shipments=ShipmentAnalytics(
                total_shipments=shipment_metrics["total_shipments"],
                status_counts=status_counts,
                overdue_shipments=shipment_metrics["overdue_shipments"],
                delivery_success_rate=delivery_success_rate,
                on_time_delivery_rate=on_time_delivery_rate
            ),

            agents=AgentAnalytics(
                **agent_metrics
            ),

            generated_at=now
        )

    # 4. City-wise analytics

    async def get_city_analytics(
        self,
        current_user: User
    ) -> list[CityAnalyticsResponse]:

        self._check_admin(current_user)

        cities = await self.repository.get_city_metrics(
            datetime.now(timezone.utc)
        )

        return [
            CityAnalyticsResponse.model_validate(city)
            for city in cities
        ]