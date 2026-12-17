from datetime import datetime
from pydantic import BaseModel
from app.core.enums import ShipmentStatus

class AllocationResponse(BaseModel):
    message: str
    assignment_id: int
    shipment_id: int
    tracking_number: str
    agent_id: int
    agent_name: str
    service_city: str
    status: ShipmentStatus
    current_workload: int
    remaining_capacity: int
class  AssignmentHistoryResponse(BaseModel):
    assignment_id: int
    shipment_id: int
    agent_id: int
    assigned_by: int
    created_at: datetime
    ended_at: datetime | None
    is_active: bool
    