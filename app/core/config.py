from functools import lru_cache
from typing import Literal
from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    APP_NAME: str="Smart Shipment Management API"
    APP_VERSION: str="1.0.0"
    APP_DESCRIPTION: str="Logistics shipment and managment api"
    DEBUG:bool = False
    ENVIRONMENT :Literal["development","testing","production"] = "development"
    API_V1_PREFIX:str = "/api/v1"
    DATABASE_URL:str 
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

@lru_cache()
def get_settings() -> Settings:
    return Settings()
    
settings = Settings()