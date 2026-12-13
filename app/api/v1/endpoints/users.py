
from fastapi import APIRouter, Depends

from app.dependencies.auth import (
    get_current_user,
    require_roles
)
from app.core.enums import UserRole
from app.models.user import User
from app.schemas.user import UserResponse


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get(
    "/me",
    response_model=UserResponse
)
async def get_my_profile(
    current_user: User = Depends(get_current_user)
):

    return current_user


@router.get("/admin-only")
async def admin_only(
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
):

    return {
        "message": "Admin access granted",
        "user_id": current_user.id
    }


@router.get("/customer-only")
async def customer_only(
    current_user: User = Depends(
        require_roles(UserRole.CUSTOMER)
    )
):

    return {
        "message": "Customer access granted",
        "user_id": current_user.id
    }
