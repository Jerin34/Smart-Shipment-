from app.core.enums import ShipmentStatus
from app.core.shipment_rules import is_valid_transition

def test_valid_shipment_transaction():
    assert is_valid_transition(
        ShipmentStatus.ASSIGNED,
        ShipmentStatus.PICKED_UP
    ) is True