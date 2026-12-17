from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

from app.models.user import User
from app.models.delivery_agent import DeliveryAgent

from app.repositories.user_repository import UserRepository
from app.repositories.agent_repository import AgentRepository

from app.schemas.agent import (
    AgentCreate,
    AgentUpdate,
    AgentResponse
)

from app.core.enums import UserRole
from app.core.security import hash_password
from app.core.exceptions import ConflictError, NotFoundError
from app.core.constants import SUPPORTED_CITIES


class AgentService:

    def __init__(self, db: AsyncSession):

        self.db = db

        self.user_repository = UserRepository(db)

        self.agent_repository = AgentRepository(db)
    
    async def _build_response(self,agent:DeliveryAgent) -> AgentResponse:
        workload = await self.agent_repository.get_current_workload(agent.id)
        return AgentResponse(
            id=agent.id,
            user_id=agent.user_id,
            name=agent.user.name,
            email=agent.user.email,
            vehicle_type=agent.vehicle_type,
            service_city=agent.service_city,
            max_capacity=agent.max_capacity,
            current_workload=workload,
            remaining_capacity=max(
                0, agent.max_capacity - workload
            ),
            is_available=agent.is_available,
            is_active=agent.user.is_active,
            created_at=agent.created_at,
            updated_at=agent.updated_at
        )
        
    async def create_agent(self,data:AgentCreate)-> AgentResponse:
        try:
            email = str(data.email).lower()
            existing_user = await self.user_repository.get_by_email(email)
            if existing_user:
                raise ConflictError("Email already registered")
            password_hash = await run_in_threadpool(
                hash_password,data.password
            ) 
            user = User(
                name=data.name.strip(),
                email=email,
                password_hash=password_hash,
                role=UserRole.DELIVERY_AGENT,
                is_active=True
            )
            user = await self.user_repository.create(user)
            agent = DeliveryAgent(
                user_id=user.id,
                vehicle_type=data.vehicle_type,
                service_city=data.service_city,
                max_capacity=data.max_capacity,
                is_available=data.is_available
            )
            agent =  await self.agent_repository.create(agent)
            agent = await self.agent_repository.get_by_id(agent.id)
            response = await self._build_response(agent)
            await self.db.commit()
            return response
        except IntegrityError as exe:
            await self.db.rollback()
            if getattr(exe.orig, "sqlstate", None) == "23505":
                raise ConflictError("Email already registered") from exe
            raise
        except Exception:

            await self.db.rollback()

            raise
            
    async def get_agent(self,agent_id:int)->AgentResponse:
        agent = await self.agent_repository.get_by_id(agent_id)
        if agent is None:
            raise NotFoundError("Agent not found")
        return await self._build_response(agent)
        
            

    async def list_agents(
        self,
        service_city: str | None = None,
        is_available: bool | None = None
    ) -> list[AgentResponse]:

        if service_city is not None:

            for city in SUPPORTED_CITIES:

                if city.lower() == service_city.strip().lower():
                    service_city = city
                    break

            else:
                raise ConflictError("Unsupported service city")

        agents = await self.agent_repository.list_agents(
            service_city=service_city,
            is_available=is_available
        )

        return [
            await self._build_response(agent)
            for agent in agents
        ]
        
        
    async def update_agent(
        self,
        agent_id: int,
        data: AgentUpdate
    ) -> AgentResponse:

        try:
            agent = await self.agent_repository.get_by_id(
                agent_id,
                for_update=True
            )

            if agent is None:
                raise NotFoundError("Delivery agent not found")

            updates = data.model_dump(exclude_unset=True)

            if any(value is None for value in updates.values()):
                raise ConflictError("Fields cannot be null")

            workload = await self.agent_repository.get_current_workload(
                agent.id
            )

            if "max_capacity" in updates:
                if updates["max_capacity"] < workload:
                    raise ConflictError(
                        "Capacity cannot be below current workload"
                    )

            if "service_city" in updates:
                if updates["service_city"] != agent.service_city and workload > 0:
                    raise ConflictError(
                        "Cannot change city while active assignments exist"
                    )

            for field, value in updates.items():
                setattr(agent, field, value)

            agent = await self.agent_repository.update(agent)

            agent = await self.agent_repository.get_by_id(
                agent.id
            )

            response = await self._build_response(agent)

            await self.db.commit()

            return response

        except Exception:
            await self.db.rollback()
            raise