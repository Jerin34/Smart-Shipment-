from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.enums import UserRole
from app.dependencies.auth import require_roles
from app.models.user import User

from app.schemas.agent import (
    AgentCreate,
    AgentUpdate,
    AgentResponse
)

from app.services.agent_service import AgentService


router = APIRouter(
    prefix="/agents",
    tags=["Delivery Agents"]
)
@router.post(
    "",
    response_model=AgentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_agent(
    data: AgentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
) -> AgentResponse:

    service = AgentService(db)

    return await service.create_agent(data)

@router.get(
    "",
    response_model=list[AgentResponse]
)
async def list_agents(
    service_city: str | None = None,
    is_available: bool | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
) -> list[AgentResponse]:

    service = AgentService(db)

    return await service.list_agents(
        service_city=service_city,
        is_available=is_available
    )
    
@router.get(
    "/{agent_id}",
    response_model=AgentResponse
)
async def get_agent(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
) -> AgentResponse:

    service = AgentService(db)

    return await service.get_agent(agent_id)

@router.patch(
    "/{agent_id}",
    response_model=AgentResponse
)
async def update_agent(
    agent_id: int,
    data: AgentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
) -> AgentResponse:

    service = AgentService(db)

    return await service.update_agent(
        agent_id,
        data
    )