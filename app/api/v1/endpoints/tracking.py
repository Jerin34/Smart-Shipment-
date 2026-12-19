from fastapi import APIRouter,Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies.auth import get_current_user

from app.models.user import User

from app.schemas.tracking import PrivateTrackingResponse

from app.services.tracking_service import TrackingService
from app.schemas.tracking import PublicTrackingResponse

from app.dependencies.rate_limit import rate_limit

router = APIRouter(
    prefix="/tracking",
    tags=["Tracking"]
)
@router.get(
    "/{tracking_number}",
    response_model=PublicTrackingResponse,
    dependencies=[
        Depends(
            rate_limit(
                scope="public_tracking",
                limit=30,
                window=60,
                fail_open=True
            )
        )
    ]
)
async def get_public_tracking(
    tracking_number: str,
    db: AsyncSession = Depends(get_db)
):
    service = TrackingService(db)

    return await service.get_public_tracking(
        tracking_number
    )
@router.get(
    "/{tracking_number}/private",
    response_model=PrivateTrackingResponse
)
async def get_private_tracking(
    tracking_number: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    service = TrackingService(db)

    return await service.get_private_tracking(
        tracking_number=tracking_number,
        current_user=current_user
    )