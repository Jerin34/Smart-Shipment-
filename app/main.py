import asyncio
from fastapi import FastAPI
from fastapi import Depends,HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.core.config import settings
from fastapi import Request
from fastapi.responses import JSONResponse
from app.api.v1.router import api_router
from app.core.exceptions import AppException
from redis.exceptions import RedisError
from app.db.redis import check_redis_connection
from app.db.redis import close_redis
from app.tasks.overdue_tasks import run_overdue_scheduler
from contextlib import asynccontextmanager, suppress

@asynccontextmanager
async def lifespan(app: FastAPI):

    scheduler_task = asyncio.create_task(
        run_overdue_scheduler()
    )

    try:

        yield

    finally:

        scheduler_task.cancel()

        with suppress(asyncio.CancelledError):

            await scheduler_task

        await close_redis()

app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan
)

@app.get('/')
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}"
            }
@app.get('/health')
async def health():
    return {
        "Status":"health",
        "service":"shipment-management",
        "version":settings.APP_VERSION
    }
@app.get('/health/db')
async def database_health(db:AsyncSession=Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        return {
            "status":"healthy",
            "database":"connected"
        }
    except Exception as e:
        print(f"Database error: {type(e).__name__}: {e}")
        raise HTTPException(status_code=503,detail="Database connection failed or unavailable")
    
@app.get("/health/redis")
async def redis_health():
    try:
        if await check_redis_connection():
            return {
                "status":"healthy",
                "redis":"connected"
            }
    except RedisError:
        raise HTTPException(status_code=503,detail="Redis connection failed or unavailable")

app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX
)
@app.exception_handler(AppException)
async def app_exception_handler(
    request: Request,
    exc: AppException
):

    headers = {}

    if exc.status_code == 401:
        headers["WWW-Authenticate"] = "Bearer"

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.message
        },
        headers=headers
    )