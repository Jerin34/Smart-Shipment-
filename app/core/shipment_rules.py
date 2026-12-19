from app.core.enums import ShipmentStatus

ALLOWED_STATUS_TRANSITIONS = {
    ShipmentStatus.CREATED: {
        ShipmentStatus.ASSIGNED,
        ShipmentStatus.CANCELLED
    },
    ShipmentStatus.ASSIGNED: {
        ShipmentStatus.PICKED_UP,
        ShipmentStatus.CANCELLED
    },
    ShipmentStatus.PICKED_UP: {
        ShipmentStatus.IN_TRANSIT
    },
    ShipmentStatus.IN_TRANSIT: {
        ShipmentStatus.OUT_FOR_DELIVERY,
    },
    ShipmentStatus.OUT_FOR_DELIVERY: {
        ShipmentStatus.DELIVERED,
        ShipmentStatus.FAILED
    },
    ShipmentStatus.DELIVERED: set(),
    ShipmentStatus.FAILED: set(),
    ShipmentStatus.CANCELLED: set()
}
TERMINAL_STATUSES = {
    ShipmentStatus.DELIVERED,
    ShipmentStatus.FAILED,
    ShipmentStatus.CANCELLED
}

def is_valid_transition(
    current_status: ShipmentStatus,
    new_status: ShipmentStatus
)->bool:
    return new_status in ALLOWED_STATUS_TRANSITIONS.get(current_status,set())