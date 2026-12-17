from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator
)
from app.core.constants import SUPPORTED_CITIES

class AgentCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )
    name: str = Field(min_length=2,max_length=50)
    email:EmailStr
    password:str=Field(min_length=8,max_length=50)
    vehicle_type:str = Field(min_length=2,max_length=50)
    service_city:str
    max_capacity:int = Field(default=10,ge=1,le=100)
    is_available:bool = True
    @field_validator("service_city")
    @classmethod
    def validate_city(cls, value:str) -> str:
        for city in SUPPORTED_CITIES:
            if city.lower() == value.lower():
                return city
        raise ValueError("City not supported")

class AgentUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )
    vehicle_type:str |None = Field(
        default=None,
        min_length=2,
        max_length=50
    )
    service_city:str |None = None
    max_capacity:int |None = Field(default=None,ge=1,le=100)
    is_available:bool |None = None
    @field_validator("service_city")
    @classmethod
    def validate_city(cls, value:str) -> str|None:
        if value is None:
            return None
        for city in SUPPORTED_CITIES:
            if city.lower() == value.lower():
                return city
        raise ValueError("City not supported")

class AgentResponse(BaseModel):
    model_config = ConfigDict(
        form_attributes=True
    )
    id:int
    user_id:int
    name:str
    email:EmailStr
    vehicle_type:str
    service_city:str
    max_capacity:int
    current_workload:int
    remaining_capacity:int
    is_available:bool
    is_active:bool
    created_at:datetime
    updated_at:datetime