from unittest.mock import AsyncMock

from app.core.enums import UserRole, ShipmentStatus

from app.repositories.analytics_repository import AnalyticsRepository


async def test_dashboard_admin(
    client,
    authenticate,
    monkeypatch
):

    authenticate(UserRole.ADMIN)

    status_counts = {
        status: 0
        for status in ShipmentStatus
    }

    status_counts[ShipmentStatus.DELIVERED] = 8
    status_counts[ShipmentStatus.FAILED] = 2

    monkeypatch.setattr(
        AnalyticsRepository,
        "get_shipment_metrics",
        AsyncMock(return_value={
            "total_shipments": 10,
            "status_counts": status_counts,
            "overdue_shipments": 0,
            "on_time_deliveries": 6
        })
    )

    monkeypatch.setattr(
        AnalyticsRepository,
        "get_agent_metrics",
        AsyncMock(return_value={
            "total_agents": 5,
            "available_agents": 4,
            "active_assignments": 0
        })
    )

    response = await client.get(
        "/api/v1/analytics/dashboard"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["shipments"]["total_shipments"] == 10

    assert data["shipments"]["delivery_success_rate"] == 80.0

    assert data["shipments"]["on_time_delivery_rate"] == 75.0

    assert data["agents"]["available_agents"] == 4


async def test_dashboard_customer_forbidden(
    client,
    authenticate
):

    authenticate(UserRole.CUSTOMER)

    response = await client.get(
        "/api/v1/analytics/dashboard"
    )

    assert response.status_code == 403


async def test_dashboard_without_authentication(client):

    response = await client.get(
        "/api/v1/analytics/dashboard"
    )

    assert response.status_code == 401