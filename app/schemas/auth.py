from pydantic import BaseModel,EmailStr,Field,field_validator

class UserRegister(BaseModel):
    name:str=Field(min_length=2,max_length=100)
    email:EmailStr
    password:str=Field(min_length=8,max_length=100)
    @field_validator("name")
    @classmethod
    def validate_name(cls,value:str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Name must be at least 2 characters long")
        return value

class UserLogin(BaseModel):
    email:EmailStr
    password:str = Field(min_length=8,max_length=120)

class TokenResponse(BaseModel):
    access_token:str
    token_type:str = "bearer"
    
    