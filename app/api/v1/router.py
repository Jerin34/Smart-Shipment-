from fastapi import APIRouter
from app.api.v1.endpoints import auth,users,shipments,agents,tracking,analytics

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(shipments.router)
api_router.include_router(agents.router)
api_router.include_router(tracking.router)
api_router.include_router(analytics.router)