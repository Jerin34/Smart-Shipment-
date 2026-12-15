from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field,ConfigDict,field_validator
from app.core.enums import ShipmentStatus,ShipmentPriority
from app.core.constants import SUPPORTED_CITIES

class ShipmentCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )
    recipient_name:str = Field(min_length=2,max_length=100)
    recipient_phone: str = Field(
        pattern=r"^\+?[0-9]{10,15}$"
    )
    package_description: str = Field(
        min_length=3, max_length=255
    )
    weight_kg: Decimal = Field(
        gt=0,
        max_digits=8,
        decimal_places=2
    )
    origin_city: str
    pickup_address: str = Field(
        min_length=10, max_length=500
    )
    destination_city: str
    delivery_address: str = Field(
        min_length=10, max_length=500
    )
    priority: ShipmentPriority = ShipmentPriority.NORMAL
    @field_validator("origin_city","destination_city")
    @classmethod
    def validate_city(cls,value:str) -> str:
        for city in SUPPORTED_CITIES:
            if city.lower() == value.lower():
                return city
        raise ValueError(f"Unsupported City Service")
    
class ShipmentUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )
    recipient_name: str = Field(
        default=None, min_length=2, max_length=100
    )

    recipient_phone: str = Field(
        default=None,
        pattern=r"^\+?[0-9]{10,15}$"
    )

    package_description: str = Field(
        default=None, min_length=3, max_length=255
    )

    weight_kg: Decimal = Field(
        default=None,
        gt=0,
        max_digits=8,
        decimal_places=2
    )

    pickup_address: str = Field(
        default=None, min_length=10, max_length=500
    )

    delivery_address: str = Field(
        default=None, min_length=10, max_length=500
    )

    priority: ShipmentPriority = Field(default=None)

class ShipmentResponse(BaseModel):

    id: int
    tracking_number: str
    sender_id: int

    recipient_name: str
    recipient_phone: str

    package_description: str
    weight_kg: Decimal

    origin_city: str
    pickup_address: str

    destination_city: str
    delivery_address: str

    priority: ShipmentPriority
    status: ShipmentStatus

    estimated_delivery_at: datetime
    delivered_at: datetime | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
class ShipmentListResponse(BaseModel):
    items: list[ShipmentResponse]
    total:int
    page:int
    limit:int
    total_pages:int