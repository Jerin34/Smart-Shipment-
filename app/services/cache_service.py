import logging

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import settings
from app.db.redis import redis_client

from app.utils.cache_keys import public_tracking_cache_key

logger = logging.getLogger(__name__)

async def invalidate_public_tracking(tracking_number:str) -> None:
    cache_key = public_tracking_cache_key(tracking_number)
    await cache_service.delete(cache_key)


class CacheService:
    def __init__(self,client: Redis = redis_client):
        self.client = client
        
    async def get(self,key:str) -> str | None:
        try:
            return await self.client.get(key)
        except RedisError:
            logger.warning("Redis cache read failed")
            return None
    
    async def set(self,key:str,value:str,ttl:int | None = None) -> bool:
        if ttl is None:
            ttl = settings.CACHE_TTL_SECONDS
        if ttl <= 0:
            raise ValueError("TTL must be positive")
        try:
            return bool(await self.client.set(key,value,ex=ttl))
        except RedisError:
            logger.warning("Redis cache write failed")
            return False
    async def delete(self,key:str) -> bool:
        try:
            return bool(await self.client.delete(key))
        except RedisError:
            logger.warning("Redis cache delete failed")
            return False
cache_service = CacheService()