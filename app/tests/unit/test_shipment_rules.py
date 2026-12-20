import pytest

from app.core.enums import ShipmentStatus as S

from app.core.shipment_rules import is_valid_transition


@pytest.mark.parametrize(
    "current,new,expected",
    [
        (S.CREATED, S.ASSIGNED, True),
        (S.ASSIGNED, S.PICKED_UP, True),
        (S.PICKED_UP, S.IN_TRANSIT, True),
        (S.IN_TRANSIT, S.OUT_FOR_DELIVERY, True),
        (S.OUT_FOR_DELIVERY, S.DELIVERED, True),
        (S.OUT_FOR_DELIVERY, S.FAILED, True),
        (S.CREATED, S.CANCELLED, True),
        (S.ASSIGNED, S.CANCELLED, True),
        (S.CREATED, S.DELIVERED, False),
        (S.ASSIGNED, S.DELIVERED, False),
        (S.DELIVERED, S.IN_TRANSIT, False),
        (S.FAILED, S.ASSIGNED, False),
        (S.CANCELLED, S.CREATED, False),
        (S.ASSIGNED, S.ASSIGNED, False)
    ]
)
def test_shipment_transitions(current, new, expected):

    assert is_valid_transition(current, new) == expected