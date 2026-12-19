from datetime import datetime

from pydantic import BaseModel,Field,ConfigDict

from app.core.enums import ShipmentStatus

from app.schemas.shipment import ShipmentResponse

class ShipmentStatusUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    
    status: ShipmentStatus
    remarks : str | None = Field(default=None,max_length=500)
    
class TrackingEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id :int
    previous_status:ShipmentStatus |None
    new_status : ShipmentStatus
    changed_by:int
    remarks: str | None
    created_at: datetime
    
class ShipmentStatusUpdateResponse(BaseModel):
    shipment_id:int
    tracking_number:str
    previous_status:ShipmentStatus
    current_status: ShipmentStatus
    message:str
    updated_at:datetime

class PublicTrackingEvent(BaseModel):

    status: ShipmentStatus

    created_at: datetime


class PublicTrackingResponse(BaseModel):

    tracking_number: str

    status: ShipmentStatus

    estimated_delivery_at: datetime

    delivered_at: datetime | None

    events: list[PublicTrackingEvent]
    
    
class PrivateTrackingResponse(BaseModel):

    shipment: ShipmentResponse

    events: list[TrackingEventResponse]