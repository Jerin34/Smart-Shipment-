
from fastapi import Depends
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.core.exceptions import (
    AuthenticationError,
    ForbiddenError
)
from app.core.enums import UserRole
from app.db.session import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: AsyncSession = Depends(get_db)
) -> User:

    if credentials is None:
        raise AuthenticationError(
            "Authentication required"
        )

    token = credentials.credentials

    payload = decode_access_token(token)

    if payload is None:
        raise AuthenticationError(
            "Invalid or expired access token"
        )

    try:
        user_id = int(payload["sub"])

        if user_id <= 0:
            raise ValueError()

    except (KeyError, ValueError, TypeError):
        raise AuthenticationError(
            "Invalid token subject"
        )

    repository = UserRepository(db)

    user = await repository.get_by_id(user_id)

    if user is None:
        raise AuthenticationError("User not found")

    if not user.is_active:
        raise ForbiddenError("Account is inactive")

    return user


def require_roles(*allowed_roles: UserRole):

    async def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:

        if current_user.role not in allowed_roles:
            raise ForbiddenError(
                "Insufficient permissions"
            )

        return current_user

    return role_checker
