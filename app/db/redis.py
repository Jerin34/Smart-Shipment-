from redis.asyncio import Redis

from app.core.config import settings

redis_client = Redis.from_url(settings.REDIS_URL,decode_responses=True,socket_connect_timeout=3,socket_timeout=3)
async def check_redis_connection()-> bool:
    return bool(await redis_client.ping())
async def close_redis() -> None:
    await redis_client.aclose()
