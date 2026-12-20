from datetime import datetime

from pydantic import BaseModel

from app.core.enums import ShipmentStatus


class ShipmentAnalytics(BaseModel):

    total_shipments: int

    status_counts: dict[ShipmentStatus, int]

    overdue_shipments: int

    delivery_success_rate: float | None

    on_time_delivery_rate: float | None


class AgentAnalytics(BaseModel):

    total_agents: int

    available_agents: int

    active_assignments: int


class DashboardResponse(BaseModel):

    shipments: ShipmentAnalytics

    agents: AgentAnalytics

    generated_at: datetime


class CityAnalyticsResponse(BaseModel):

    destination_city: str

    total_shipments: int

    delivered_shipments: int

    failed_shipments: int

    overdue_shipments: int