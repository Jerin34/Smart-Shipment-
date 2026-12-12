from enum import Enum

class UserRole(str,Enum):
    ADMIN = "ADMIN"
    CUSTOMER = "CUSTOMER"
    DELIVERY_AGENT= "DELIVERY_AGENT"

class ShipmentStatus(str,Enum):
    CREATED="CREATED"
    ASSIGNED = "ASSIGNED"
    PICKED_UP = "PICKED_UP"
    IN_TRANSIT = "IN_TRANSIT"
    OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"
    DELIVERED = "DELIVERED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
class ShipmentPriority(str,Enum):
   LOW = "LOW"
   NORMAL ="NORMAL"
   HIGH = "HIGH"