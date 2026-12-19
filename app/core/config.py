from functools import lru_cache
from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    APP_NAME: str="Smart Shipment Management API"
    APP_VERSION: str="1.0.0"
    APP_DESCRIPTION: str="Logistics shipment and managment api"
    DEBUG:bool = False
    ENVIRONMENT :Literal["development","testing","production"] = "development"
    API_V1_PREFIX:str = "/api/v1"
    DATABASE_URL:str 
    JWT_SECRET_KEY: str=Field(min_length=32)
    JWT_ALGORITHM: Literal["HS256"] = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,gt=0
    )
    REDIS_URL:str = "redis://localhost:6379/0"
    CACHE_TTL_SECONDS: int = 60
    OVERDUE_CHECK_INTERVAL_SECONDS: int = 300
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

@lru_cache()
def get_settings() -> Settings:
    return Settings()
    
settings = Settings()