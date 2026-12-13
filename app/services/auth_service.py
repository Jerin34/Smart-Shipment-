from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool
from app.core.enums import UserRole

from app.core.security import (
    hash_password,verify_password,create_access_token
)
from app.core.exceptions import (
    ConflictError,AuthenticationError,ForbiddenError
)
from app.models.user import User
from app.schemas.auth import(
    UserRegister,UserLogin,TokenResponse
)
from app.repositories.user_repository import UserRepository

class AuthService:
    def __init__(self,db:AsyncSession):
        self.db=db
        self.user_repository=UserRepository(db)
    async def register(self,data:UserRegister) -> User:
        email = str(data.email).strip().lower()
        existing_User = await self.user_repository.get_by_email(email)
        if existing_User:
            raise ConflictError("Email already exists")
        hashed_password = await run_in_threadpool(hash_password,data.password)
        user = User(
            name=data.name,
            email=email,
            password_hash=hashed_password,
            role=UserRole.CUSTOMER,
            is_active=True
        )
        try:
            await self.user_repository.create(user)
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            if getattr(exc.orig,"sqlstate",None) == "23505":
                raise ConflictError("Email already exists") from exec
            raise
        return user
    async def login(self,data:UserLogin) -> TokenResponse:
        email=str(data.email).strip().lower()
        user = await self.user_repository.get_by_email(email)
        if user is None:
            raise AuthenticationError("Invalid Email or Password")
        valid_password = await run_in_threadpool(
            verify_password,
            data.password,
            user.password_hash
        )
        if not valid_password:
            raise AuthenticationError()
        if not user.is_active:
            raise ForbiddenError("Account is inactive")
        access_token = create_access_token(user.id)
        return TokenResponse(
            access_token=access_token,
            token_type="bearer"
        )

        