from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserRole

from app.db.session import get_db

from app.dependencies.auth import require_roles

from app.models.user import User

from app.services.analytics_service import AnalyticsService

from app.schemas.analytics import ( DashboardResponse,CityAnalyticsResponse) 

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)
@router.get(
    "/dashboard",
    response_model=DashboardResponse
)
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user:User = Depends(require_roles(UserRole.ADMIN))
):
    service = AnalyticsService(db)
    return await service.get_dashboard(current_user)

@router.get(
    "/cities",
    response_model=list[CityAnalyticsResponse]
)
async def get_city_analytics(db:AsyncSession=Depends(get_db),current_user:User =Depends(require_roles(UserRole.ADMIN))):
    service = AnalyticsService(db)
    return await service.get_city_analytics(current_user)
                             
