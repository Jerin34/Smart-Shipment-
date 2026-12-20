from app.core.enums import UserRole


async def test_health_endpoint(client):

    response = await client.get("/health")

    assert response.status_code == 200


async def test_invalid_shipment_status(
    client,
    authenticate
):

    authenticate(UserRole.DELIVERY_AGENT)

    response = await client.patch(
        "/api/v1/shipments/1/status",
        json={
            "status": "INVALID_STATUS",
            "remarks": "Testing validation"
        }
    )

    assert response.status_code == 422


async def test_private_tracking_without_authentication(
    client
):

    response = await client.get(
        "/api/v1/tracking/SHP-TEST/private"
    )

    assert response.status_code == 401