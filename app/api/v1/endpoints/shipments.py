from fastapi import APIRouter,Depends,Query,status,BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.enums import (
    UserRole,
    ShipmentStatus,
    ShipmentPriority
)
from app.dependencies.auth import (
    get_current_user,
    require_roles
)

from app.tasks.notification_tasks import (send_shipment_status_notification)

from app.models.user import User
from app.schemas.shipment import (
    ShipmentCreate,
    ShipmentUpdate,
    ShipmentResponse,
    ShipmentListResponse
)

from app.schemas.allocation import (
    AllocationResponse,
    AssignmentHistoryResponse
)
from app.schemas.tracking import (
    ShipmentStatusUpdate,
    ShipmentStatusUpdateResponse
)

from app.services.shipment_service import ShipmentService
from app.services.allocation_service import AllocationService
from app.services.lifecycle_service import LifecycleService

router = APIRouter(
    prefix="/shipments",
    tags=["shipments"]
)

@router.post(
    "",
    response_model=ShipmentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_shipment(
    data: ShipmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CUSTOMER)
    )
) -> ShipmentResponse:

    service = ShipmentService(db)

    shipment = await service.create_shipment(
        data,
        current_user
    )

    return ShipmentResponse.model_validate(shipment)

@router.get(
    "",
    response_model=ShipmentListResponse
)
async def list_shipments(
    status: ShipmentStatus | None = None,
    priority: ShipmentPriority | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.CUSTOMER
        )
    )
) -> ShipmentListResponse:

    service = ShipmentService(db)

    return await service.list_shipments(
        current_user=current_user,
        status=status,
        priority=priority,
        page=page,
        limit=limit
    )

@router.get(
    "/{shipment_id}",
    response_model=ShipmentResponse
)
async def get_shipment(
    shipment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.CUSTOMER
        )
    )
) -> ShipmentResponse:

    service = ShipmentService(db)

    shipment = await service.get_shipment(
        shipment_id,
        current_user
    )

    return ShipmentResponse.model_validate(shipment)

@router.patch(
    "/{shipment_id}",
    response_model=ShipmentResponse
)
async def update_shipment(
    shipment_id: int,
    data: ShipmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CUSTOMER)
    )
) -> ShipmentResponse:

    service = ShipmentService(db)

    shipment = await service.update_shipment(
        shipment_id,
        data,
        current_user
    )

    return ShipmentResponse.model_validate(shipment)

@router.post(
    "/{shipment_id}/cancel",
    response_model=ShipmentResponse
)
async def cancel_shipment(
    shipment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CUSTOMER)
    )
) -> ShipmentResponse:

    service = ShipmentService(db)

    shipment = await service.cancel_shipment(
        shipment_id,
        current_user
    )

    return ShipmentResponse.model_validate(shipment)

@router.patch(
    "/{shipment_id}/status",
    response_model=ShipmentStatusUpdateResponse
)
async def update_shipment_status(
    shipment_id: int,
    data: ShipmentStatusUpdate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.DELIVERY_AGENT)
    )
):

    service = LifecycleService(db)

    response = await service.update_status(
        shipment_id=shipment_id,
        data=data,
        current_user=current_user
    )

    background_tasks.add_task(
        send_shipment_status_notification,
        shipment_id=response.shipment_id,
        tracking_number=response.tracking_number,
        status=response.current_status.value
    )

    return response
    
@router.post(
    "/{shipment_id}/assign",
    response_model=AllocationResponse,
    status_code=status.HTTP_201_CREATED
)
async def assign_shipment(shipment_id: int,db: AsyncSession = Depends(get_db),current_user: User = Depends(require_roles(UserRole.ADMIN) ))-> AllocationResponse:
    service  = AllocationService(db)
    result = await service.assign_shipment(
        shipment_id,
        current_user
    )

    return AllocationResponse.model_validate(result)
@router.get(
    "/{shipment_id}/assignments",
    response_model=list[AssignmentHistoryResponse]
)
async def get_assignment_history(
    shipment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.CUSTOMER
        )
    )
) -> list[AssignmentHistoryResponse]:

    service = AllocationService(db)

    results = await service.get_assignment_history(
        shipment_id,
        current_user
    )

    return [
        AssignmentHistoryResponse.model_validate(item)
        for item in results
    ]
@router.get(
    "/reports/overdue",
    response_model=list[ShipmentResponse]
)
async def list_overdue_shipments(
    page: int = Query(default=1, ge=1),

    limit: int = Query(default=20, ge=1, le=100),

    db: AsyncSession = Depends(get_db),

    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
):

    service = ShipmentService(db)

    return await service.list_overdue_shipments(
        current_user=current_user,
        page=page,
        limit=limit
    )