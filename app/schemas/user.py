from datetime import datetime
from pydantic import BaseModel,ConfigDict,EmailStr
from app.core.enums import UserRole

class UserResponse(BaseModel):
    id:int
    name:str
    email:EmailStr
    role:UserRole
    is_active:bool
    creating_at:datetime
    model_config = ConfigDict(from_attributes=True)