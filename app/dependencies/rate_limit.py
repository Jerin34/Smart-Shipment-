import logging

from fastapi import Request,HTTPException
from redis.exceptions import RedisError

from app.db.redis import redis_client

logger = logging.getLogger(__name__)

RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

local ttl = redis.call('TTL', KEYS[1])

return {count, ttl}
"""

def rate_limit(scope:str,limit:int,window:int=60,fail_open:bool=False):
    async def dependency(request:Request) -> None:
        client_ip = (
            request.client.host
            if request.client
            else "unknown"
        )
        key = f"shipment:rate_limit:{scope}:{client_ip}"
        try:
            count,ttl = await redis_client.eval(
                RATE_LIMIT_SCRIPT,1,key,window
            )
        except RedisError:
            logger.warning("Redis rate limiter unavailable")
            if fail_open:
                return
            raise HTTPException(
                status_code=503,
                detail="Service temporarily unavailable"
            )
        if count > limit:
              raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later.",
                headers={
                    "Retry-After": str(max(1, ttl))
                }
            )
    return dependency

